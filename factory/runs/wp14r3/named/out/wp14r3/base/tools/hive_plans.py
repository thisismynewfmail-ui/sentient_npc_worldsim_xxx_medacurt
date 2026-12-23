"""ASCII plans of a v2 hive, one per deck and walking level (docs/factory-design/design/layout.md, Appendix A's legend).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hive_plans.py SIZE [DOCTRINE] [SEED] [--full] [--out <path>]

Prints to stdout, or with --out writes the file there (a directory: plans_<size>_<doctrine>_<seed>.txt in it).  A path
inside the repository - or inside any git working tree above it - is refused (exit 2): tool output never goes into it
(the factory plan, 5.4).  SIZE small | medium | large; DOCTRINE harvest (default) | labor | archive | transport | choir;
SEED 1234 (default).  The plan is drawn as stamped today (the old kinds' devices; every other planned
placement an empty bay) or, with --full, with every built device (the new kinds by stand-ins).  Local coordinates before
the hive's rotation: x across (a | on the ruler every 10), z down (the gate's side at the top).

Legend: . a standing cell (: over a grate, , over resin, = a belt), ? a standing cell nobody reaches, # solid, | bars,
D a door, ^ > v < stairs (pointing the way up), o open air with no floor under it, ~ + / air under a walkway (a slab or
grate, another floor, stairs), _ air over something that is no floor, ' a non-solid fixture, % glass, ! conduit,
G gullet, V vault; devices by the glyphs below (anchor and slot cells).
"""
import collections
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sentient.ai import nav                                    # noqa: E402
from sentient.hollow import hive_gen2 as G2                    # noqa: E402
from sentient.hollow.hive2 import walk as W                    # noqa: E402
from sentient.hollow.hive2.grid import AIR                     # noqa: E402
from sentient.world import blocks as B                         # noqa: E402

GLYPH = {
    "carousel": "C", "tally": "T", "shelfward": "n", "censer": "c", "carillon": "B", "lavage": "L", "drover": "R",
    "consoler": "k", "mimic": "m", "lexicon": "x", "ignition": "I", "lung": "U", "orrery": "O", "spinneret": "s",
    "thorn": "t", "bellows": "b", "bloom": "w", "orchard": "h", "arbour": "a", "inmost": "H", "lattice": "l", "murmur": "u",
    "galvanic": "g", "stepmill": "M", "galley": "y", "yoke": "Y", "palate": "p", "somnarium": "z", "mindseye": "e",
    "mirrorhands": "i", "throatway": "@", "vigil": "1", "ganglion": "N",
    "berth": "r", "frame": "F", "cocoon": "K", "loom": "W", "memory": "Q", "cradle": "d", "organ": "8", "dynamo": "Z",
    "maw": "A", "vine": "j", "echo": "E", "skinvat": "S", "rest": "q", "nexus": "X", "stand": "&", "pen": "P",
}


def deck_lines(plan, world, R, feet, x0, x1, z0, z1, cells, upper=7):
    g = plan["grid"]
    devs = {}
    for d in plan["devices"]:
        if d["kind"] != "pen" and d.get("parts") and tuple(d["a"]) not in cells:
            continue                                            # (an empty bay: drawn as what it is)
        for c in [d["a"]] + list(d.get("sc", ()) or ()):
            k = (int(c[0]), int(c[2]))
            if k not in devs:
                devs[k] = (GLYPH.get(d["kind"], "?"), int(c[1]))
    out = []
    for z in range(z0, z1 + 1):
        row = []
        for x in range(x0, x1 + 1):
            dv = devs.get((x, z))
            if dv is not None and feet - 1 <= dv[1] <= feet + upper:
                row.append(dv[0])
                continue
            b = world.get(x, feet, z)
            below = world.get(x, feet - 1, z)
            if g.get(x, feet, z) is None and g.get(x, feet - 1, z) is None:
                ch = " "
            elif b and B.SHAPE[b] == "door":
                ch = "D"
            elif b == B.HOLLOW_BARS:
                ch = "|"
            elif b and B.SHAPE[b] == "stairs":
                ch = "^>v<"[world.get_meta(x, feet, z) & 3]
            elif b == 0 and below and B.SHAPE[below] == "stairs":
                ch = "^>v<"[world.get_meta(x, feet - 1, z) & 3]
            elif nav.node_ok(world, x, feet, z):
                ch = {B.HOLLOW_GRATE: ":", B.HOLLOW_BELT: "=", B.HOLLOW_RESIN: ","}.get(below, ".")
                if (x, feet, z) not in R:
                    ch = "?"
            elif b == 0 or b is None:
                up = next((yy for yy in range(feet + 1, feet + upper + 1) if nav.node_ok(world, x, yy, z)
                           and g.get(x, yy - 1, z) is not None), None)
                if up is not None:
                    ub = world.get(x, up - 1, z)
                    ch = "/" if ub == B.HOLLOW_STAIRS else "~" if ub in (B.HOLLOW_SLAB, B.HOLLOW_DECK, B.HOLLOW_GRATE) else "+"
                elif b == 0 and not below:
                    ch = "o"
                elif b == 0:
                    ch = "_"
                else:
                    ch = " "
            else:
                ch = {B.HOLLOW_BELT: "=", B.HOLLOW_VAULT: "V", B.HOLLOW_GULLET: "G", B.HOLLOW_GLASS: "%",
                      B.HOLLOW_CONDUIT: "!"}.get(b, "#" if B.SOLID[b] else "'")
            row.append(ch)
        out.append("".join(row).rstrip())
    return out


def inside(path, root):
    """Is `path` (or would it be, once written) inside `root`?  Both resolved through symlinks."""
    p = os.path.realpath(os.path.abspath(path))
    r = os.path.realpath(os.path.abspath(root))
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:
        return False


def repository_of(path):
    """The git working tree `path` is (or would be) inside: this repository, or the nearest directory above it that holds
    a .git (a checkout, a worktree, a clone) - else None."""
    if inside(path, ROOT):
        return os.path.realpath(ROOT)
    d = os.path.realpath(os.path.abspath(path))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        if i + 1 >= len(argv):
            print("hive_plans: --out needs a path")
            return 2
        out = argv[i + 1]
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    size = args[0] if args else "medium"
    doctrine = args[1] if len(args) > 1 else "harvest"
    seed = int(args[2]) if len(args) > 2 else 1234
    full = "--full" in argv
    if out is not None:
        if os.path.isdir(out) or out.endswith(("/", os.sep)):
            out = os.path.join(out, "plans_%s_%s_%d.txt" % (size, doctrine, seed))
        repo = repository_of(out)
        if repo is not None:
            print("hive_plans: refused - %s is inside a repository (%s); give a path outside it" % (out, repo))
            return 2
    lines = []
    emit = lines.append if out is not None else print
    plan = G2.build_hive2(seed, doctrine, size)
    cells = G2.overlay(plan, present=(lambda s: not s["id"].startswith("grow:")) if full else None, standins=full)
    g = plan["grid"]
    world = W.World(g, plan["columns"], plan["y_max"], overlay=cells)
    allow = W.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2))
    R = W.nav_reach(world, tuple(plan["gate"]["outside"]), allow)
    view = "every device (new kinds by stand-ins)" if full else "as stamped today"
    emit("# %s %s, seed %d, %s: %d devices, %d growth slots, %d walked cells" % (size, doctrine, seed, view,
                                                                               len(plan["devices"]), len(plan["alcoves"]), len(R)))
    for dk in plan["decks"]:
        feet, hi = dk["feet"], dk["top"]
        xs, zs = [], []
        for x in range(g.x0, g.x0 + g.nx):
            for z in range(g.z0, g.z0 + g.nz):
                if any(g.get(x, y, z) == AIR for y in range(feet, hi + 1)):
                    xs.append(x)
                    zs.append(z)
        x0, x1, z0, z1 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1
        levels = [(feet, x0, x1, z0, z1, None)]
        by = collections.Counter(c[1] for c in R if feet < c[1] <= hi)
        for yl in sorted((y for y, n in by.items() if n >= 40), reverse=True):
            cs = [c for c in R if c[1] == yl]
            levels.append((yl, min(c[0] for c in cs) - 2, max(c[0] for c in cs) + 2, min(c[2] for c in cs) - 2,
                           max(c[2] for c in cs) + 2, len(cs)))
        for (y, ax0, ax1, az0, az1, n) in levels:
            what = "upper level (feet %d, %d walked cells)" % (y, n) if n else "(feet %d)" % y
            emit("=== %s deck %d %s %s: x %d..%d (columns), z %d..%d (rows)" % (size, dk["id"], dk["name"], what, ax0, ax1,
                                                                                   az0, az1))
            emit("     " + "".join(("|" if x % 10 == 0 else " ") for x in range(ax0, ax1 + 1)))
            for z, ln in zip(range(az0, az1 + 1), deck_lines(plan, world, R, y, ax0, ax1, az0, az1, cells)):
                emit("%4d %s" % (z, ln))
            emit("")
    if out is not None:
        d = os.path.dirname(os.path.abspath(out))
        os.makedirs(d, exist_ok=True)
        with open(out + ".tmp", "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        os.replace(out + ".tmp", out)
        print("hive_plans: %s %s, seed %d -> %s (%d lines)" % (size, doctrine, seed, out, len(lines)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
