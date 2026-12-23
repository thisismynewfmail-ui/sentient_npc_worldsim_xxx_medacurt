"""Scratch: build any arrangement of the worktree's generator and look at it (contacts between rooms, decks apart, sheets)."""
import collections, math, os, sys, time
ROOT = os.environ.get("Z6_ROOT", "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-z6")
sys.dont_write_bytecode = True
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import build as HB, variants as VR
from sentient.hollow.hive2.grid import UNDEF, AIR
from sentient.world import blocks as B

SPANS = {}
_carve = HB.Hive2.carve_spans
def _rec(self, name, spans, *a, **k):
    n = _carve(self, name, spans, *a, **k)
    SPANS.setdefault(n, []).append(dict(spans))
    return n
HB.Hive2.carve_spans = _rec

def spec(d2=VR.HOME2, d3=VR.HOME3, **forms):
    """The number of a variant with these arrangements and forms (added to the table of this process)."""
    v = VR.Variant(d2, d3, **forms)
    VR.TABLE = VR.TABLE + (v,)
    return len(VR.TABLE) - 1

def build(var, size, doctrine="harvest", seed=1234, strict=True):
    SPANS.clear()
    h = G2.build(seed, doctrine, size, strict=strict, variant=var)
    plan = G2._assemble(h, h.reach, True, time.time())
    return h, plan, {k: list(v) for k, v in SPANS.items()}

SKELETON = ("spoke", "throat", "column", "landing", "stair", "tower", "relay")
def contacts(plan, spans):
    """{(a, b): n}: pairs of carved volumes of one deck that open into each other (adjacent or shared open cells)."""
    g = plan["grid"]
    own = collections.defaultdict(set)
    for name, lst in spans.items():
        for sp in lst:
            for (x, z), (y0, y1) in sp.items():
                for y in range(y0, y1 + 1):
                    if g.get(x, y, z) == AIR:
                        own[(x, y, z)].add(name)
    out = collections.Counter()
    for c, names in own.items():
        if len(names) > 1:
            for a in names:
                for b in names:
                    if a < b:
                        out[(a, b)] += 1
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            q = (c[0] + d[0], c[1] + d[1], c[2] + d[2])
            o = own.get(q)
            if o:
                for a in names:
                    for b in o:
                        if a != b:
                            out[(min(a, b), max(a, b))] += 1
    return out

def separation(plan):
    """Columns outside the column of landings, the stairs and the shafts where two decks are not parted by an opaque cube."""
    g = G2.materialize(plan, G2.overlay(plan, present=lambda sp: True, standins=True, tanks=True))
    rl = HB.COLUMN[plan["size"]][1]
    skip = set()
    for n, r in plan["rooms"].items():
        if r["kind"] in ("stair", "shaft"):
            b = r["box"]
            skip |= {(x, z) for x in range(b[0] - 1, b[3] + 2) for z in range(b[2] - 1, b[5] + 2)}
    bad = []
    op = lambda v: v is not None and v != AIR and B.OPAQUE[v] and B.SHAPE[v] == "cube"
    for x in range(g.x0, g.x0 + g.nx):
        for z in range(g.z0, g.z0 + g.nz):
            if math.hypot(x + .5 - 30, z + .5 - 30) <= rl + 1.2 or (x, z) in skip:
                continue
            for (hi, lo) in ((-14, -17), (-25, -28)):   # an open cell at or above the upper deck's feet ... the lower deck's upper air
                up = any(g.get(x, y, z) is not None and not op(g.get(x, y, z)) for y in (hi, hi + 1))
                dn = any(g.get(x, y, z) is not None and not op(g.get(x, y, z)) for y in (lo, lo + 1, lo - 1))
                if up and dn and not any(op(g.get(x, y, z)) for y in range(lo, hi)):
                    bad.append((x, z, hi, [g.get(x, y, z) and B.block_name(g.get(x, y, z)) for y in range(lo - 1, hi + 1)]))
    return bad

# ------------------------------------------------------------------------------------------------- sheets
COL = {"hall": (150, 110, 80), "quarters": (120, 100, 140), "corridor": (110, 120, 120), "spoke": (90, 105, 115), "throat": (75, 95, 120),
       "landing": (95, 115, 105), "alcove": (150, 140, 90), "stair": (170, 150, 60), "shaft": (60, 60, 90), "mezzanine": (140, 90, 90)}
KC = {"old": (235, 235, 210)}
def sheet(items, out, deck=2, px=7, cols=None):
    """items: [(title, h, plan)] side by side; one deck, its feet level: floors tinted by room kind, devices, doors, belts, rails."""
    from PIL import Image, ImageDraw, ImageFont
    feet = {1: -14, 2: -25, 3: -36}[deck]
    font = ImageFont.load_default()
    X0, X1, Z0, Z1 = -37, 91, -24, 84
    W, H = (X1 - X0 + 1) * px, (Z1 - Z0 + 1) * px + 14
    cols = cols or len(items)
    rows = -(-len(items) // cols)
    im = Image.new("RGB", (W * cols, H * rows), (12, 12, 14))
    dr = ImageDraw.Draw(im)
    for n, (title, h, plan) in enumerate(items):
        ox, oy = (n % cols) * W, (n // cols) * H + 14
        g = plan["grid"]
        rix_rooms = [(k, r) for k, r in plan["rooms"].items() if r["deck"] == deck or r["kind"] == "stair"]
        vol = {k: (r["box"][3] - r["box"][0] + 1) * (r["box"][5] - r["box"][2] + 1) for k, r in rix_rooms}
        rix_rooms.sort(key=lambda kr: -vol[kr[0]])
        tint = {}
        for k, r in rix_rooms:
            b = r["box"]
            if not (b[1] - 2 <= feet <= b[4]):
                continue
            for x in range(b[0], b[3] + 1):
                for z in range(b[2], b[5] + 1):
                    tint[(x, z)] = COL.get(r["kind"], (100, 100, 100))
        for x in range(X0, X1 + 1):
            for z in range(Z0, Z1 + 1):
                v, u = g.get(x, feet, z), g.get(x, feet - 1, z)
                if v is None and u is None:
                    continue
                if v == AIR:
                    c = tint.get((x, z), (200, 60, 200))
                    if u is not None and B.SHAPE[u] == "stairs": c = (190, 170, 70)
                    elif u == B.HOLLOW_GRATE: c = tuple(int(q * .8) for q in c)
                    elif u == AIR: c = (30, 30, 60)
                    elif u == B.HOLLOW_LAMP: c = tuple(min(255, q + 35) for q in c)
                elif v is None:
                    c = (24, 24, 26)
                elif v == B.HOLLOW_BARS: c = (40, 170, 170)
                elif v == B.HOLLOW_DOOR: c = (250, 60, 60)
                elif v == B.HOLLOW_BELT: c = (60, 140, 60)
                elif v == B.HOLLOW_GULLET: c = (40, 230, 60)
                elif v == B.HOLLOW_GLASS: c = (120, 170, 255)
                elif v == B.HOLLOW_CONDUIT: c = (200, 120, 60)
                elif B.SHAPE[v] == "stairs": c = (220, 200, 90)
                elif v == B.HOLLOW_BONE: c = (62, 60, 54)
                elif v == B.HOLLOW_FLESH: c = (74, 40, 40)
                else: c = (44, 44, 48)
                dr.rectangle([ox + (x - X0) * px, oy + (z - Z0) * px, ox + (x - X0 + 1) * px - 2, oy + (z - Z0 + 1) * px - 2], fill=c)
        def spot(c, col, r=.5):
            cx, cz = ox + (c[0] - X0 + .5) * px, oy + (c[2] - Z0 + .5) * px
            dr.ellipse([cx - r * px, cz - r * px, cx + r * px, cz + r * px], fill=col)
        def bar(a, f, col):
            dx, dz = B.DIRS[f]
            cx, cz = ox + (a[0] - X0 + .5) * px, oy + (a[2] - Z0 + .5) * px
            dr.line([cx, cz, cx + dx * px * .9, cz + dz * px * .9], fill=col, width=2)
        for d in G2.specs_of(plan):
            if d["deck"] != deck:
                continue
            grow = d["id"].startswith("grow:")
            col = (110, 110, 110) if grow else (255, 230, 120)
            if d.get("fp") and not grow:
                b = d["fp"]
                dr.rectangle([ox + (b[0] - X0) * px, oy + (b[2] - Z0) * px, ox + (b[3] - X0 + 1) * px - 1, oy + (b[5] - Z0 + 1) * px - 1], outline=(255, 200, 80))
            for p in d["parts"]:
                if feet - 1 <= p[1] <= feet + 7:
                    spot(p, col, .32)
            spot(d["a"], (255, 140, 60) if not grow else (140, 140, 140), .45)
            bar(d["a"], d["f"], (255, 255, 255))
        for t in plan["tanks"]:
            if t["deck"] == deck:
                b = t["box"]
                dr.rectangle([ox + (b[0] - X0) * px, oy + (b[2] - Z0) * px, ox + (b[3] - X0 + 1) * px - 1, oy + (b[5] - Z0 + 1) * px - 1], fill=(70, 90, 200))
        for al in plan["alcoves"]:
            if al["deck"] == deck and al["spec"] is None:
                spot(al["a"], (90, 220, 220), .5)
        for t in plan["tubes"]:
            pts = [p for p in t["pts"]]
            for a, b in zip(pts, pts[1:]):
                if feet <= a[1] <= feet + 11 and feet <= b[1] <= feet + 11:
                    dr.line([ox + (a[0] - X0) * px, oy + (a[2] - Z0) * px, ox + (b[0] - X0) * px, oy + (b[2] - Z0) * px], fill=(200, 80, 160), width=1)
        for p in plan["posts"]:
            if p["deck"] == deck:
                spot(p["p"], (80, 200, 255), .4)
        for k, r in plan["rooms"].items():
            if r["deck"] == deck and r["kind"] in ("hall", "quarters", "throat") and (vol.get(k, 0) > 60):
                b = r["box"]
                dr.text((ox + (b[0] - X0) * px + 3, oy + (b[2] - Z0) * px + 2), k, fill=(255, 255, 255), font=font)
        dr.text((ox + 4, oy - 13), title, fill=(255, 255, 160), font=font)
    im.save(out)
    return im.size
