"""ASCII plans of a v2 plan, one per deck (scratch)."""
from grid import B, UNDEF, AIR
from sentient.ai import nav

KIND_CH = {}


def deck_plan(plan, world, feet, x0, x1, z0, z1, upper=6, legend=None, reach=None):
    """One line per z, one char per x: what a walker meets at this deck's level (feet) and above it (catwalks)."""
    g = plan["grid"]
    devs = {}
    for d in plan["devices"]:
        a = tuple(d["a"])
        devs[(a[0], a[2])] = devs.get((a[0], a[2])) or (d, a[1])
        for c in d.get("sc", ()) or ():
            devs.setdefault((c[0], c[2]), (d, c[1]))
    lines = []
    for z in range(z0, z1 + 1):
        row = []
        for x in range(x0, x1 + 1):
            ch = " "
            dv = devs.get((x, z))
            if dv is not None and feet - 1 <= dv[1] <= feet + upper:
                ch = dv[0].get("ch") or "?"
                row.append(ch)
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
                ch = "."
                if below == B.HOLLOW_GRATE:
                    ch = ":"
                elif below == B.HOLLOW_LAMP:
                    ch = "*"
                elif below == B.HOLLOW_BELT:
                    ch = "="
                elif below == B.HOLLOW_RESIN:
                    ch = ","
                if reach is not None and (x, feet, z) not in reach:
                    ch = "?"
            elif b == 0 or b is None:
                # open air with no floor here: a void (shaft, core) or a walkway above
                up = None
                for yy in range(feet + 1, feet + upper + 1):
                    if nav.node_ok(world, x, yy, z) and (g.get(x, yy - 1, z) not in (None, UNDEF)):
                        up = yy
                        break
                if up is not None:
                    ch = "~" if world.get(x, up - 1, z) in (B.HOLLOW_SLAB, B.HOLLOW_DECK, B.HOLLOW_GRATE) else "+"
                    if world.get(x, up - 1, z) == B.HOLLOW_STAIRS:
                        ch = "/"
                elif b == 0 and (below == 0 or below is None):
                    ch = "o"
                elif b == 0:
                    ch = "_"
                else:
                    ch = " "
            elif b == B.HOLLOW_BELT:
                ch = "="
            elif b in (B.HOLLOW_VAULT,):
                ch = "V"
            elif b == B.HOLLOW_GULLET:
                ch = "G"
            elif b == B.HOLLOW_GLASS:
                ch = "%"
            elif b == B.HOLLOW_CONDUIT:
                ch = "!"
            elif b and B.SOLID[b]:
                ch = "#"
            else:
                ch = "'"
            row.append(ch)
        lines.append("".join(row).rstrip())
    return lines
