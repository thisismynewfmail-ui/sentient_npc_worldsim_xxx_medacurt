"""rails.py <root> <variants|all> <sizes>: ways1's own hall loops (hive2/ways._halls) laid in each hall's frame of every variant, and the
ring's two lanes along the winding Long Throat: which are free (ways.prove), which are not and what stands there."""
import sys, os, math, collections
root = sys.argv[1]; sys.path.insert(0, root)
from sentient.hollow import hive_gen2 as G2, ways_path as WP
from sentient.hollow.hive2 import ways as WY, common as C, variants as VR
FR = {"d2.sanguine": "sanguine", "d2.recovery": "recovery", "d2.warm": "root_hall?", "d2.combs": "warm_gallery", "d2.bobbins": "mill_gallery", "d2.lower": "lower_ward",
      "d2.post.heart": "sanguine", "d2.post.cantor": "crown", "d3.loom": "loom_hall", "d3.loom.belt": "loom_hall", "d3.loom.crane": "loom_hall", "d3.post.designs": "wright_studio",
      "d3.coil": "coil_hall", "d3.coil.rope": "coil_hall", "d3.well": "well_hall", "d3.screw.1": "well_hall", "d3.screw.2": "well_hall", "d3.post.gel": "gut_annex"}
class Rooms(dict):
    pass
class View:
    def __init__(s, h, v):
        s.size, s.tubes, s.doctrine = h.size, h.tubes, h.doctrine
        s.rooms = {}
        for k, r in h.rooms.items():
            s.rooms[k] = dict(r, box=v.room_box(k) if v is not h else r["box"])
        s.h = h
    def __getattr__(s, k):
        return getattr(s.h, k)
vs = range(len(VR.TABLE)) if sys.argv[2] == "all" else [int(q) for q in sys.argv[2].split(",")]
def runs(bad):
    out = []
    for b in sorted(bad):
        if out and b - out[-1][1] <= 2: out[-1][1] = b
        else: out.append([b, b])
    return out
for size in sys.argv[3].split(","):
    base = {}
    for v in ([0] + [q for q in vs if q]):
        h = G2.build(1234, "harvest", size, variant=v)
        sp = WY.Space(h.g, h.rooms, h.specs + [d for d in h.devices if not d.get("parts")], h.tubes, h.stairs, h.tanks, h.reach)
        cache = {}
        res = []
        ids = [w[0] for w in WY._halls(View(h, h))]
        for wid in ids:
            if wid not in FR: continue
            fn = FR[wid]
            if fn == "root_hall?":
                fn = "warm_gallery" if size == "small" else "root_hall"
            fr = h.frame(fn)
            if fn not in cache:
                cache[fn] = {w[0]: w for w in WY._halls(View(h, fr))}
            _id, m, deck, loop, pts, k, mix, halls, extra = cache[fn][wid]
            P = [list(p) for p in pts]
            for p in P:
                p[0], p[2] = fr.point(p[0], p[2])
            w = {"id": wid, "m": m, "loop": loop, "pts": P, "rock": []}; w.update(extra)
            path = WP.fillet(P, loop)
            w["rock"] = WY.bore(sp, w, path)
            rl = sum(b - a for a, b in w["rock"])
            f = WY.prove(sp, w, path)
            c = collections.Counter((q[0], q[2] if q[0] in ("body", "tube") else "") for q in f)
            if v == 0: base[wid] = (rl, set(c))
            new = {k_: n for k_, n in c.items() if k_ not in base[wid][1]}
            if new or rl > base[wid][0] + 0.6:
                at = sorted({round(q[1]) for q in f})
                res.append("%s: rock %.1f m (first %.1f) %s at s %s" % (wid, rl, base[wid][0], dict(new), at[:4]))
        print("%s v%d halls: %s" % (size, v, "all as free as in the first plan" if not res else ""))
        for r in res: print("      " + r)
        for deck, F in ((2, -25), (3, -36)):
            bad = collections.defaultdict(lambda: collections.defaultdict(list))
            for r0 in (28.55, 27.45):
                for b in range(360):
                    q = []
                    for bb in (b - 0.5, b + 0.5):
                        rr = r0 + C.bend(h, deck, bb); a = math.radians(bb)
                        q.append([30 + rr * math.cos(a), F + 5.5, 30 + rr * math.sin(a), 0])
                    w = {"id": "ring", "m": "rack", "loop": False, "pts": q, "rock": []}
                    for f in WY.prove(sp, w):
                        if f[0] != "climb":
                            bad[r0][(f[0], f[2] if f[0] in ("body", "tube") else "")].append(b)
            print("   d%d ring: %s" % (deck, "; ".join("r %.2f %s" % (r0, ", ".join("%s %s" % ("/".join(x for x in k_ if x), runs(set(bs))) for k_, bs in bad[r0].items()) or "free") for r0 in (28.55, 27.45))))
        sys.stdout.flush()
