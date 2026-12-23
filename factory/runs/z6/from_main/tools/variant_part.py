# ---------------------------------------------------------------------------------------------------------- o  the layout variants
VAR_DOCTRINES = ("harvest", "labor")              # (every variant is proved in both; the first plan in all five doctrines)
# seeds and the variants their hives were first founded as.  A hive's record holds its seed alone: a change here turns every
# hive of every save into another factory than the one that stands in its chunks
FOUNDED = {}
_FIRST = {}                                       # (size, doctrine) -> the first plan's facts (first_facts), kept per process


def _back(dx, dz, f):
    """An offset turned back by a facing: what lies in front of a device comes to lie north."""
    for _ in range(-f & 3):
        dx, dz = -dz, dx
    return dx, dz


def own_shape(d):
    """A placement as it is seen from its own anchor with its front to the north: its parts with their turns, its slots,
    paths, footprint and stand as offsets turned back by the way it faces."""
    from sentient.build.blueprint import rotate_meta
    from sentient.hollow import devices as DV
    a, f = d["a"], int(d["f"])

    def cell(c):
        X, Z = _back(c[0] - a[0], c[2] - a[2], f)
        return [round(X, 2), round(c[1] - a[1], 2), round(Z, 2)]

    def point(c):
        X, Z = _back(c[0] - a[0] - 0.5, c[2] - a[2] - 0.5, f)
        return [round(X, 2), round(c[1] - a[1], 2), round(Z, 2)] + list(c[3:])

    def meta(name, m):
        bid = HB.block_of(name)
        return (int(m) - f) & 3 if bid is None else rotate_meta(bid, int(m), -f & 3)
    out = {k: d[k] for k in ("kind", "slots", "deck", "tier", "wall", "sp", "var", "station") if k in d}
    out["stand"] = cell(d["stand"])
    out["parts"] = sorted([cell(p), p[3], meta(p[3], p[4])] for p in d["parts"])
    if d.get("sc"):
        out["sc"] = [cell(c) + [(int(q) - f) & 3 for q in c[3:4]] for c in d["sc"]]
    if d.get("fp"):
        p0, p1 = cell(d["fp"][:3]), cell(d["fp"][3:])
        out["fp"] = [min(u, v) for u, v in zip(p0, p1)] + [max(u, v) for u, v in zip(p0, p1)]
    for keys, fn in ((DV.SPEC_CELL, cell), (DV.SPEC_CELLS, lambda v: [cell(c) for c in v]), (DV.SPEC_POINT, point),
                     (DV.SPEC_MAP, lambda v: {n: cell(c) for n, c in v.items()})):
        for key in keys:
            if d.get(key) is not None and not isinstance(d[key], str):
                out[key] = fn(d[key])
    return json.dumps(out, sort_keys=True)


def shapes(plan):
    """{placement id: own_shape} of everything placed in a plan: built devices and growth slots of a hall's own."""
    return {d["id"].replace("grow:", ""): own_shape(d) for d in G2.specs_of(plan)}


def steps_from_gate(plan, info):
    """{cell: steps} from the gate's outside over the walk's own moves."""
    fwd = collections.defaultdict(list)
    for to, frm in info["edges"].items():
        for c in frm:
            fwd[c].append(to)
    start = tuple(plan["gate"]["outside"])
    dist = {start: 0}
    dq = collections.deque([start])
    while dq:
        c = dq.popleft()
        for q in fwd[c]:
            if q not in dist:
                dist[q] = dist[c] + 1
                dq.append(q)
    return dist


def hall_steps(plan, info):
    """{hall: the mean steps from the gate to its devices' stands} below the surface."""
    dist = steps_from_gate(plan, info)
    by = collections.defaultdict(list)
    for d in plan["devices"]:
        if d["deck"] and tuple(d["stand"]) in dist:
            by[d["hall"]].append(dist[tuple(d["stand"])])
    return {k: sum(v) / len(v) for k, v in by.items()}


def _opaque(v):
    return v is not None and v != AIR and v != UNDEF and B.OPAQUE[v] and B.SHAPE[v] == "cube"


def sights(plan, grid):
    """{(deck, sector): how many cells one looks out from the landing's edge along a spoke, at eye height, to the first
    solid one} (the better of the spoke's two middle rows; a door is no wall)."""
    rl = HB.COLUMN[plan["size"]][1]
    out = {}
    for deck in (2, 3):
        y = HB.FEET[deck] + 1
        for s, (dx, dz) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
            best = 0
            for off in (-1, 0):
                n = 0
                while n < 60:
                    r = int(rl) + 1 + n
                    x = 30 + off if dx == 0 else (30 + r if dx > 0 else 29 - r)
                    z = 30 + off if dz == 0 else (30 + r if dz > 0 else 29 - r)
                    v = grid.get(x, y, z)
                    if v is None or _opaque(v):
                        break
                    n += 1
                best = max(best, n)
            out[(deck, s)] = best
    return out


def throat_width(plan, R, deck):
    """The narrowest the Long Throat is anywhere round: the longest unbroken run of walked floor along each bearing (at
    2 degrees, in quarter cells) about where the way is there, the least of them."""
    y = HB.FEET[deck]
    b = plan["rooms"]["throat_d%d" % deck]["box"]
    least = (99.0, None)
    for bearing in range(0, 360, 2):
        a = math.radians(bearing)
        run = best = 0
        for i in range(int(22 / 0.25), int(34 / 0.25)):
            r = i * 0.25
            c = (int(math.floor(30 + r * math.cos(a))), y, int(math.floor(30 + r * math.sin(a))))
            run = run + 1 if c in R and b[0] <= c[0] <= b[3] and b[2] <= c[2] <= b[5] else 0
            best = max(best, run)
        least = min(least, (best * 0.25, bearing))
    return least


def not_parted(plan, grid):
    """Columns in which an open cell of one deck lies over an open cell of the next with no solid cell between them (the
    column's core and landings, the stairs and the shafts apart: they join the decks)."""
    rl = HB.COLUMN[plan["size"]][1]
    skip = set()
    for r in plan["rooms"].values():
        if r["kind"] in ("stair", "shaft"):
            b = r["box"]
            skip |= {(x, z) for x in range(b[0] - 1, b[3] + 2) for z in range(b[2] - 1, b[5] + 2)}
    out = []
    g = grid
    for i in range(g.nx):
        for k in range(g.nz):
            x, z = g.x0 + i, g.z0 + k
            if math.hypot(x + 0.5 - 30, z + 0.5 - 30) <= rl + 1.2 or (x, z) in skip:
                continue
            base = (i * g.nz + k) * g.ny - g.y0
            for upper, lower in ((1, 2), (2, 3)):
                up, dn = HB.FEET[upper], HB.DECKS2[lower - 1]["top"]
                hi = next((y for y in (up - 1, up, up + 1) if g.ids[base + y] != UNDEF and not _opaque(g.ids[base + y])), None)
                lo = next((y for y in (dn + 1, dn, dn - 1) if g.ids[base + y] != UNDEF and not _opaque(g.ids[base + y])), None)
                if hi is not None and lo is not None and not any(_opaque(g.ids[base + y]) for y in range(lo, hi + 1)):
                    out.append((x, z, upper))
    return out


def room_class(name, r):
    """A room's name without what counts connectors and tells which side of the column they lie on."""
    if r["kind"] == "alcove" and (name.startswith("ring_alcove") or name[:3] in ("d1_", "d2_", "d3_")):
        return None
    if name[:3] in ("d1_", "d2_", "d3_", "s_c", "s_a"):
        return None
    return name


def first_facts(size, doctrine):
    """What the first plan of a size and doctrine is, for its variants to be held against."""
    got = _FIRST.get((size, doctrine))
    if got is None:
        p = G2.build_hive2(SEEDS[0], doctrine, size, variant=0)
        g = G2.materialize(p, G2.overlay(p, present=lambda s: not s["id"].startswith("grow:"), standins=True, tanks=True))
        world = HW.World(g, p["columns"], p["y_max"])
        edges = {}
        HW.nav_reach(world, tuple(p["gate"]["outside"]), HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)),
                     keys=True, edges=edges)
        got = _FIRST[(size, doctrine)] = {
            "shapes": shapes(p), "rooms": p["rooms"], "counts": p["counts"], "steps": hall_steps(p, {"edges": edges}),
            "sights": sights(p, g), "tubes": [(t["id"], t["kind"], t["r"]) for t in p["tubes"]],
            "doors": sorted((d["deck"], d["role"], len(d["cells"])) for d in p["doors"]),
            "tanks": [(t["id"], t["kind"], t["room"]) for t in p["tanks"]],
            "stations": [(s["name"], s["deck"], s["run"]) for s in p["stations"]],
            "belts": [(ln["id"], ln["deck"], len(ln["cells"])) for ln in p["belt_lines"]]}
    return got


def check_variant(plan, v, tag, info, grid):
    """o: a layout variant held against the first plan of its size and doctrine (`info`: its walk, `grid`: every device in)."""
    size, var = plan["size"], VR.TABLE[v]
    first = first_facts(size, plan["doctrine"])
    check(plan["variant"] == v, "a plan that does not say which variant it is", "%s %s" % (tag, plan.get("variant")))
    # the same rooms: names, kinds and decks (a small hive's one gallery may be the other of the two), every hall its size
    north = size == "small" and var.form("gallery", size) == "north"

    def named(rooms):
        return {(room_class(k, r) or "").replace("shelf_n", "shelf_s") if north else room_class(k, r): (r["kind"], r["deck"])
                for k, r in rooms.items() if room_class(k, r)}
    a, b = named(plan["rooms"]), named(first["rooms"])
    check(a == b, "o: rooms, their kinds or decks not the first plan's", "%s %s" % (tag, sorted(set(a.items()) ^ set(b.items()))[:6]))
    for k, r in plan["rooms"].items():
        r0 = first["rooms"].get(k)
        if r0 is None or r["kind"] not in ("hall", "quarters", "throat", "mezzanine"):
            continue
        dims = [sorted((q["box"][3] - q["box"][0], q["box"][5] - q["box"][2])) + [q["box"][4] - q["box"][1]] for q in (r, r0)]
        if k == "coil_hall" and var.form("coil", size) == "narrow" and size != "small":
            dims[0] = sorted((dims[0][0] + 5, dims[0][1])) + dims[0][2:]
        check(dims[0][:2] == dims[1][:2] and dims[1][2] - 1 <= dims[0][2] <= dims[1][2], "o: a hall not the size it has in the first plan",
              "%s %s %s, there %s" % (tag, k, dims[0], dims[1]))
        if r["kind"] == "throat":
            check(r["box"] == r0["box"], "o: a Long Throat out of its square", "%s %s %s" % (tag, k, r["box"]))
    # every placement as in the first plan, seen from its own front
    sh, sh0 = shapes(plan), dict(first["shapes"])
    if north:
        # (a small hive's north gallery: the tiers, the grille and the censer the north gallery of a larger one has)
        big = first_facts("medium", plan["doctrine"])["shapes"]
        known = {json.dumps({q: w for q, w in json.loads(x).items() if q != "var"}, sort_keys=True) for k, x in big.items()
                 if k.startswith(("shelfward", "censer"))}
        for k in [q for q in sh if q.startswith(("shelfward", "censer"))]:
            x = json.dumps({q: w for q, w in json.loads(sh[k]).items() if q != "var"}, sort_keys=True)
            check(x in known or sh[k] == sh0.get(k), "o: a placement not what it is in the first plan (the north gallery)",
                  "%s %s %s" % (tag, k, sh[k][:300]))
            sh.pop(k)
        sh0 = {k: x for k, x in sh0.items() if not k.startswith(("shelfward", "censer"))}
    check(set(sh) == set(sh0), "o: placements not the first plan's", "%s %s" % (tag, sorted(set(sh) ^ set(sh0))[:6]))
    for k in sh:
        if k in sh0 and sh[k] != sh0[k]:
            x, y = json.loads(sh[k]), json.loads(sh0[k])
            fail("o: a placement mirrored, bent or parted from what is its own", "%s %s %s" % (
                tag, k, ["%s: %s, there %s" % (q, str(x.get(q))[:160], str(y.get(q))[:160]) for q in sorted(set(x) | set(y))
                         if x.get(q) != y.get(q)][:3]))
    # the same mains, tanks, doors, stations and belts
    for what, got in (("tubes", [(t["id"], t["kind"], t["r"]) for t in plan["tubes"]]),
                      ("doors", sorted((d["deck"], d["role"], len(d["cells"])) for d in plan["doors"])),
                      ("tanks", [(t["id"], t["kind"], t["room"]) for t in plan["tanks"]]),
                      ("stations", [(s["name"], s["deck"], s["run"]) for s in plan["stations"]]),
                      ("belts", [(ln["id"], ln["deck"], len(ln["cells"])) for ln in plan["belt_lines"]])):
        check(got == first[what], "o: the plan's %s not the first plan's" % what,
              "%s %s" % (tag, [q for q in got if q not in first[what]][:3] + [q for q in first[what] if q not in got][:3]))
    # nobody has much farther to walk
    st, st0 = hall_steps(plan, info), dict(first["steps"])
    if north:
        st0["shelf_n"] = st0.get("shelf_s", 0)
    far = {k: (round(q), round(st0.get(k, 0))) for k, q in st.items() if q > st0.get(k, 0) * WALK_MORE + 6}
    check(not far, "o: a hall much farther from the gate than in the first plan", "%s %s" % (tag, far))
    # the decks parted, the sightlines, the Long Throat, the Crown's door
    np_ = not_parted(plan, grid)
    check(not np_, "o: two decks not parted by a solid cell", "%s %d e.g. %s" % (tag, len(np_), np_[:3]))
    se = sights(plan, grid)
    for (deck, s), n in se.items():
        group = (VR.GROUPS2 if deck == 2 else VR.GROUPS3)[(var.d2 if deck == 2 else var.d3)[s]]
        home = (VR.HOME2 if deck == 2 else VR.HOME3).index(next(c for c, q in (VR.GROUPS2 if deck == 2 else VR.GROUPS3).items()
                                                                if q == group))
        check(n >= min(first["sights"][(deck, home)], SIGHT_MIN), "o: a spoke that does not look into its hall",
              "%s deck %d %s: %d cells, the first plan's %d" % (tag, deck, group, n, first["sights"][(deck, home)]))
    widths = []
    for deck in (2, 3):
        w_, at = throat_width(plan, info["R"], deck)
        widths.append(w_)
        check(w_ >= 3.0, "o: a Long Throat narrower than three", "%s deck %d %.2f at %s degrees" % (tag, deck, w_, at))
    check(plan["half"] <= G2.half_of(size), "o: a plan wider than siting reckons its size", "%s %s" % (tag, plan["half"]))
    return {"sights": se, "widths": widths, "steps": {k: (q, st0.get(k, 0)) for k, q in st.items()}}


def check_crown(plan, world, grid, tag):
    """o: without the key nobody comes from the Long Throat to the Cantor's dais: its seal-door is the only way in."""
    g = grid
    allow = HW.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    p = tuple(plan["patrols"][2][0])
    R = HW.nav_reach(world, p, allow, keys=False)
    nexus = next(d for d in plan["devices"] if d["kind"] == "nexus")
    check(R and tuple(nexus["stand"]) not in R, "o: a way into the Crown past its seal-door", "%s from %s" % (tag, p))


def check_table():
    """o: the table of variants itself, and what a record of a hive's seed means for good."""
    from sentient.hollow import devices as DV
    from sentient.hollow.hive2 import turn as TU
    check(set(TU.CELL_KEYS) == set(DV.SPEC_CELL) - {"station"} and set(TU.CELLS_KEYS) == set(DV.SPEC_CELLS) and
          set(TU.POINT_KEYS) == set(DV.SPEC_POINT) and set(TU.MAP_KEYS) == set(DV.SPEC_MAP),
          "o: turn.py does not turn the fields of a record that hold places", "")
    check(VR.TABLE[0].plain and not any(v.plain for v in VR.TABLE[1:]), "o: variant 0 is not the first plan, or another is", "")
    seen = set()
    for i, v in enumerate(VR.TABLE):
        check(sorted(v.d2) == sorted(VR.HOME2) and sorted(v.d3) == sorted(VR.HOME3), "o: an arrangement not of the four halls", str(i))
        key = (v.d2, v.d3, json.dumps(v.forms, sort_keys=True))
        check(key not in seen, "o: two variants alike", str(i))
        seen.add(key)
        for k, w in v.forms.items():
            if k == "meander":
                ok = set(w) <= {2, 3} and all(b in (VR.NE, VR.NW, VR.SW) for b in w.values())
            elif k == "quads":
                ok = set(w) <= set(VR._Q) and all(q in VR._Q[r].values() for r, q in w.items())
            else:
                ok = w in VR.FORMS.get(k, ())
            check(ok, "o: a wish no hall has a form for", "%d %s=%s" % (i, k, w))
    for s in VR.PINNED:
        check(G2.variant_of(s) == 0, "o: a pinned seed that is not the first plan", str(s))
    check({1234, 77, 7} <= set(VR.PINNED), "o: the suites' own seeds not pinned to the first plan", str(VR.PINNED))
    got = {s: G2.variant_of(s) for s in FOUNDED}
    check(FOUNDED and got == FOUNDED, "o: a seed that has become another factory (saved hives are rebuilt from their seeds)",
          str([(s, FOUNDED[s], got[s]) for s in FOUNDED if got[s] != FOUNDED[s]][:4]))
    n = collections.Counter(G2.variant_of(s) for s in range(10000, 10000 + 400 * len(VR.TABLE)))
    check(len(n) == len(VR.TABLE) and min(n.values()) > 300 and max(n.values()) < 500, "o: the variants not dealt evenly", str(n))


def run_variant(v, size, doctrine):
    """Every proof of a layout variant in one size and doctrine: (fails, examples, row)."""
    FAILS.clear()
    EXAMPLES.clear()
    tag = "%d %s/%s" % (v, size, doctrine)
    t0 = CPU()
    p = G2.build_hive2(SEEDS[0], doctrine, size, strict=True, variant=v)
    tb = CPU() - t0
    t0 = CPU()
    p2 = G2.build_hive2(SEEDS[0], doctrine, size, variant=v)
    tb = min(tb, CPU() - t0)
    same = p["grid"].ids == p2["grid"].ids and p["grid"].meta == p2["grid"].meta and p["tiles"] == p2["tiles"]
    m1, m2 = ({k: x for k, x in q.items() if k not in ("grid", "tiles", "columns", "stats")} for q in (p, p2))
    check(same and json.dumps(m1, sort_keys=True) == json.dumps(m2, sort_keys=True), "not deterministic", tag)
    check(tb < 1.5, "build_hive2 too slow", "%s %.2f s" % (tag, tb))
    check_header(p, tag, SEEDS[0], doctrine, size)
    check_extent(p, tag)
    cf = configs(p)
    check_static(p, tag, cf[0][2], cf[0][3])
    check_logistics(p, tag, cf[0][2])
    info = {}
    for name, world, grid, cells in cf:
        check_lining(grid, world, p, tag, name)
        info[name] = walk_plan(p, tag, name, world, grid, cells)
        check_pens(p, world, grid, tag)
    check_k1(p, tag, info)
    _nf, wf, gf, _cf = cf[1]
    check_escape(p, wf, gf, tag)
    check_crown(p, wf, gf, tag)
    held = check_variant(p, v, tag, info["full"], gf) if info["full"].get("R") else {}
    check_compile(p, tag, rots=((v + T.SIZES.index(size)) & 3,))
    # a hive of its own that is this variant (its record holds the seed alone): the same geometry in another dressing
    own = next(s for s in range(1, 100000) if G2.variant_of(s) == v and s not in VR.PINNED)
    q = G2.build_hive2(own, doctrine, size)
    ok, why = same_but_dressing(p["grid"], q["grid"])
    check(q["variant"] == v and ok, "a hive whose seed is a variant's is not that variant (but for its dressing)", "%s seed %d %s" % (tag, own, why))
    for name in ("today", "full"):
        R, back = info[name].get("R", {}), info[name].get("back", set())
        for c in q["spawn"]:
            check(tuple(c) in R and tuple(c) in back, "a spawn point unreached (%s)" % name, "%s seed %d %s" % (tag, own, c))
    row = (v, VR.TABLE[v].d2, VR.TABLE[v].d3, "%s/%s" % (size, doctrine), tb, len(p["devices"]), len(info["today"].get("R", ())),
           len(info["full"].get("R", ())), min(held.get("sights", {0: 0}).values()), min(held.get("widths", [0])),
           max([a_ / max(1.0, b_) for a_, b_ in held.get("steps", {0: (0, 1)}).values()]), CPU() - t0)
    return dict(FAILS), dict(EXAMPLES), row
