"""What stands round every Ganglion of a hive, in the device's own frame (origin the anchor cell's floor centre, -z the way
it faces, +x its right): for each site a map of the cells x -3..3, z -3..2 at heights y -1..4 ('#' solid, '.' open, 'S'
the stand cell, 'A' the anchor).  Read only: it builds a plan in memory and prints.

    python3 -B probe_niches.py [doctrine] [size] [seed]        (from a worktree's root)"""
import os
import sys

sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G                    # noqa: E402
from sentient.hollow.hive2 import grid as GR                  # noqa: E402
from sentient.world import blocks as B                        # noqa: E402

doc = sys.argv[1] if len(sys.argv) > 1 else "choir"
size = sys.argv[2] if len(sys.argv) > 2 else "large"
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
plan = G.build_hive2(seed, doc, size)
g = plan["grid"]
print("plan", doc, size, "seed", seed, "grid", g.nx, g.ny, g.nz, "origin", g.x0, g.y0, g.z0)
print("names in grid:", [n for n in dir(g) if not n.startswith("_")][:40])
AIR = getattr(GR, "AIR", 0)
UNDEF = getattr(GR, "UNDEF", None)


def at(x, y, z):
    try:
        return g.get(x, y, z)
    except Exception as e:                                   # (outside the grid: rock)
        return "err %s" % e


def mark(x, y, z):
    v = at(x, y, z)
    if v == AIR:
        return "."
    if v == UNDEF or v is None:
        return "~"                                           # natural ground: undefined by the plan, solid rock below
    try:
        name = B.BLOCKS[v]["name"] if isinstance(B.BLOCKS, dict) else B.BLOCKS[v].name
    except Exception:
        name = str(v)
    return "#" if name else "?"


seen = 0
for d in plan["devices"]:
    if d.get("kind") != "ganglion":
        continue
    seen += 1
    ax, ay, az = d["a"]
    f = d["f"]
    fx, fz = B.DIRS[f]
    rx, rz = B.DIRS[(f + 1) & 3]
    print("\n== %s var=%s deck=%s hall=%s anchor=%s f=%s stand=%s built=%s" % (d.get("id"), d.get("var"), d.get("deck"),
                                                                        d.get("hall") or d.get("room"), d["a"], f,
                                                                        d.get("stand"), d.get("built")))
    for y in range(4, -2, -1):
        rows = []
        for lz in range(-3, 3):
            s = ""
            for lx in range(-3, 4):
                wx, wz = ax + rx * lx - fx * lz, az + rz * lx - fz * lz
                c = mark(wx, ay + y, wz)
                if lx == 0 and lz == 0 and y == 0:
                    c = "A"
                if [wx, ay + y, wz] == list(d.get("stand") or ()):
                    c = "S"
                s += c
            rows.append(s)
        print("  y%+d  " % y + "  ".join(rows))
    print("        " + "  ".join("z=%-5d" % z for z in range(-3, 3)) + "   (columns x -3..3)")
print("\nganglia:", seen)
