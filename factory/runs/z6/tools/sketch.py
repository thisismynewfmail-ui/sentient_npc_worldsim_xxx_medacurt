"""sketch.py <root> <out file> <variants|all> <size>: decks 2 and 3 of each variant side by side at a third of their scale, one letter a 3 x 3 patch: the
room most of its floor belongs to.  The plans of the documents."""
import collections, os, sys
root = sys.argv[1]
sys.path.insert(0, root)
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import variants as VR, build as HB
from sentient.hollow.hive2.graph import RoomIndex
from sentient.world import blocks as B
AIR = 0
LET = {
    # deck 2
    "sanguine": "S", "sanguine_catwalk": "S", "mill_gallery": "g", "lower_ward": "w", "mending_hall": "m", "recovery": "R",
    "arbour_alcove1": "R", "arbour_alcove2": "R", "arbour_alcove3": "R", "arbour_alcove4": "R", "warm_gallery": "W", "root_hall": "o",
    "choir_crown": "C", "cognition_vault": "v",
    # deck 3
    "coil_hall": "E", "loom_hall": "L", "atelier_hands": "a", "wright_studio": "s", "galley_hall": "G", "well_hall": "Q",
    "night_ward": "N", "deep_rock": "D", "mill_hall": "M", "gut_annex": "u", "quarters_d3": "q",
}
def sketch(plan, deck, x0, x1, z0, z1, step=3):
    g = plan["grid"]
    y = HB.FEET[deck]
    rix = RoomIndex({k: r for k, r in plan["rooms"].items() if r["deck"] == deck or r["kind"] in ("stair", "shaft")})
    rows = []
    for zz in range(z0, z1 + 1, step):
        row = []
        for xx in range(x0, x1 + 1, step):
            c = collections.Counter()
            for x in range(xx, xx + step):
                for z in range(zz, zz + step):
                    v = g.get(x, y, z)
                    if v is None or (B.OPAQUE[v] and v and B.SHAPE[v] == "cube"):
                        continue
                    r = rix.room_of((x, y, z))
                    if r is None:
                        continue
                    k = plan["rooms"][r]["kind"]
                    ch = LET.get(r) or ("O" if k == "landing" or r == "column_core" else "=" if k in ("throat", "spoke") else "t" if k == "stair" or r.startswith("tower")
                                        else "R" if r.startswith("arbour") else "C" if r.startswith(("organ", "murmur")) else "+" if k == "alcove" else "-")
                    c[ch] += 1
            n = sum(c.values())
            row.append(" " if n < 3 else c.most_common(1)[0][0])
        rows.append("".join(row))
    return rows
def main():
    out, vs, size = sys.argv[2], sys.argv[3], sys.argv[4]
    vs = range(len(VR.TABLE)) if vs == "all" else [int(v) for v in vs.split(",")]
    L = []
    for v in vs:
        p = G2.build_hive2(1234, "harvest", size, variant=v)
        ex = p["extent"]
        seed = 1234 if v == 0 else next(s for s in range(1, 100000) if G2.variant_of(s) == v and s not in VR.PINNED)
        x0, x1, z0, z1 = -30, 89, -24, 83
        a, b = sketch(p, 2, x0, x1, z0, z1), sketch(p, 3, x0, x1, z0, z1)
        rows = [("%-42s%s" % (q, r)).rstrip() for q, r in zip(a, b)]
        while rows and not rows[0].strip():
            rows.pop(0)
        while rows and not rows[-1].strip():
            rows.pop()
        L.append("variant %d (%s / %s), %s; seed %d" % (v, VR.TABLE[v].d2, VR.TABLE[v].d3, size, seed))
        L += rows + [""]
        print("v%d done" % v); sys.stdout.flush()
    open(out, "w").write("\n".join(L) + "\n")
main()
