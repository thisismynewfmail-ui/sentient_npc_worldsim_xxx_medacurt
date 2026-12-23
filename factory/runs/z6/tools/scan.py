"""scan.py <sizes> <"D2/D3[;form=value]...">...: the structure only of each arrangement (no lights, no walk): strict errors, rooms
that open into each other compared with today's plan (spokes and towers by kind), decks apart, extents, the parts of devices that
stand in rock or over a drop.  STAGES=1 prints the time of each stage."""
import json, os, sys, time, traceback, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vtool as V
from sentient.hollow.hive2 import deck1, deck2, deck3, spots, tubes
from sentient.hollow import hive_gen2 as G2
HB, VR, B = V.HB, V.VR, V.B

def structure(var, size, doctrine="harvest", seed=1234, strict=True, seal=True):
    V.SPANS.clear()
    h = HB.Hive2(seed, doctrine, size, strict=strict, variant=var)
    h.surface_floor(); h.ramp2(); h.masks_stair(); h.lock_shaft(); h.column()
    deck1.build(h); deck2.build(h); deck3.build(h); h.surface(); spots.place(h); tubes.place(h)
    if seal:
        h.seal()
    return h, {k: list(v) for k, v in V.SPANS.items()}

GAL = [False]
class P(dict):
    pass

def planlike(h, size):
    ids = h.g.ids
    xs, zs = [], []
    nz, ny = h.g.nz, h.g.ny
    for i in range(h.g.nx):
        for k in range(nz):
            b = (i * nz + k) * ny
            if ids[b:b + ny].count(V.UNDEF) != ny:
                xs.append(i + h.g.x0); zs.append(k + h.g.z0)
    return P(grid=h.g, size=size, rooms=h.rooms, devices=h.devices, alcoves=h.alcoves, tanks=h.tanks, extent=[min(xs), min(zs), max(xs), max(zs)])

# designed differences (a variant's own): never reported
KNOWN_NEW = {("galley_link", "galley_well_link"), ("galley_hall", "galley_link"), ("mending_door", "spoke_d2"), ("keepers_link", "paddock"),
             ("coil_link", "coil_link")}
KNOWN_GONE = {("choir_crown", "spoke_d2"), ("choir_crown", "throat_d2"), ("coil_hall", "tower_se_d3"), ("sanguine", "tower_se_d2"),
              ("sanguine", "stair_d1d2_se"), ("sanguine", "tower_se_join_d2"), ("mending_door", "sanguine"), ("flight_works", "keepers_hall"),
              ("keepers_link", "spoke1_w"), ("d1_alcove", "keepers_link"), ("galley_hall", "galley_link")}
def tube_rock(h):
    """{tube: (length, length outside open cells)} of the mains."""
    import math
    out = {}
    for t in h.tubes:
        n = bad = 0
        for a, b in zip(t["pts"], t["pts"][1:]):
            L = math.dist(a, b); m = max(1, int(L * 2))
            for i in range(m + 1):
                q = [a[j] + (b[j] - a[j]) * i / m for j in range(3)]
                v = h.g.get(int(math.floor(q[0])), int(math.floor(q[1])), int(math.floor(q[2])))
                n += 1; bad += v is None or (v != 0 and B.OPAQUE[v])
        out[t["id"]] = (n / 2.0, bad / 2.0)
    return out
def norm(n):
    n = re.sub(r"^ring_alcove_(d\d)_\d+$", r"ring_alcove_\1", n)
    n = re.sub(r"^(spoke_d\d)_[nesw]$", r"\1", n)
    n = re.sub(r"^(d\d)_(alcove|corridor)\d+$", r"\1_\2", n)
    n = re.sub(r"^(murmur_alcove|organ_alcove|arbour_alcove)\d$", r"\1", n)
    if GAL[0]:
        n = n.replace("shelf_n", "shelf_s")
    return n

def graph_of(plan, spans):
    c = V.contacts(plan, spans)
    return {tuple(sorted((norm(a), norm(b)))) for (a, b) in c if norm(a) != norm(b)}

def main():
    sizes, pairs = sys.argv[1].split(","), sys.argv[2:]
    docs = os.environ.get("DOC", "harvest").split(",")
    base = {}
    ROCK = {}
    for size in sizes:
        for doc in docs:
            h, spans = structure(0, size, doc)
            pl = planlike(h, size)
            ROCK[size, doc] = tube_rock(h)
            base[size, doc] = (graph_of(pl, spans), {norm(r) for r in pl["rooms"]}, len(h.doors), len(h.tanks), sum(1 for a in h.alcoves if a["spec"] is None), len(h.devices))
    bad = 0
    for pr in pairs:
        if pr[0] == "T":
            var = int(pr[1:])
            pr = "%s %s/%s" % (pr, VR.TABLE[var].d2, VR.TABLE[var].d3)
        else:
            head, *fs = pr.split(";")
            d2, d3 = head.split("/")
            forms = {}
            for f in fs:
                k, v = f.split("=", 1)
                forms[k] = eval(v) if v[:1] in "{[0123456789T" else v
            var = V.spec(d2, d3, **forms)
        for size in sizes:
            for doc in docs:
                tag = "%s %s%s" % (pr, size, "" if len(docs) == 1 else "/" + doc)
                errs = []
                try:
                    h, spans = structure(var, size, doc)
                except Exception as e:
                    errs.append("%s: %s" % (type(e).__name__, str(e)[:200]))
                    if not isinstance(e, AssertionError):
                        errs.append(traceback.format_exc(limit=-3))
                    try:
                        h, spans = structure(var, size, doc, strict=False)
                    except Exception as e2:
                        print("ERR ", tag, errs, "%s: %s" % (type(e2).__name__, str(e2)[:200])); bad += 1
                        continue
                pl = planlike(h, size)
                GAL[0] = size == "small" and h.form("gallery") == "north"
                g, rooms, nd, nt, na, ndev = graph_of(pl, spans), {norm(r) for r in pl["rooms"]}, len(h.doors), len(h.tanks), sum(1 for a in h.alcoves if a["spec"] is None), len(h.devices)
                g0, r0, nd0, nt0, na0, ndev0 = base[size, doc]
                GAL[0] = False
                sep = V.separation(pl)
                g = g - (KNOWN_NEW - g0)
                g0 = g0 - (KNOWN_GONE - g)
                ex, bx = pl["extent"], G2.EXTENT_BOX[size]
                inside = bx[0] <= ex[0] and bx[1] <= ex[1] and ex[2] <= bx[2] and ex[3] <= bx[3]
                notes = []
                if g - g0: notes.append("opens new: %s" % sorted(g - g0))
                if g0 - g: notes.append("opens gone: %s" % sorted(g0 - g))
                if rooms - r0: notes.append("rooms new: %s" % sorted(rooms - r0))
                if r0 - rooms: notes.append("rooms gone: %s" % sorted(r0 - rooms))
                if (nd, nt, ndev) != (nd0, nt0, ndev0): notes.append("doors %d/%d tanks %d/%d devices %d/%d" % (nd, nd0, nt, nt0, ndev, ndev0))
                if na != na0: notes.append("free alcoves %d (today %d)" % (na, na0))
                tr, t0 = tube_rock(h), ROCK[size, doc]
                far = {k: "%.0f of %.0f m (today %.0f of %.0f)" % (b, n, t0.get(k, (0, 0))[1], t0.get(k, (0, 0))[0]) for k, (n, b) in tr.items()
                       if b > t0.get(k, (0, 0))[1] + 6 or n > 1.6 * max(20, t0.get(k, (0, 0))[0])}
                if far: notes.append("mains in rock: %s" % far)
                if set(tr) != set(t0): notes.append("mains %s" % sorted(set(tr) ^ set(t0)))
                if sep: notes.append("NOT APART %d %s" % (len(sep), sep[:3]))
                if not inside: notes.append("OUTSIDE %s of %s" % (ex, bx))
                st = "ERR " if errs else "BAD " if (sep or not inside or rooms != r0) else "ok  " if not notes else "note"
                bad += st in ("ERR ", "BAD ")
                print(st, tag, "ext", ex)
                for n in errs + notes:
                    print("        ", n)
                sys.stdout.flush()
    print("scan done, %d bad" % bad)

if __name__ == "__main__":
    main()
