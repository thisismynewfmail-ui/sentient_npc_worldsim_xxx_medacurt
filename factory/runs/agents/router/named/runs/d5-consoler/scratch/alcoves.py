"""Print the open cells round every Consoler of the generated hives, in the device's own frame (-z facing, +x right)."""
import sys, os
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G
from sentient.hollow.devices import DIRS
from sentient.world import blocks as B
B_DIRS = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}
print("DIRS", DIRS)
for size, doc in (("small", "labor"), ("medium", "harvest"), ("large", "choir")):
    p = G.build_hive2(1234, doc, size)
    g = p["grid"]
    print("==", size, doc, [ (d["id"], d["room"]) for d in p["devices"] if d["kind"] == "consoler"], "bays", len([a for a in p["alcoves"] if "consoler" in a["kinds"]]))
    for d in [d for d in p["devices"] if d["kind"] == "consoler"] + [a["spec"] for a in p["alcoves"] if a["kinds"] == ["consoler"] and a.get("spec")]:
        f = d.get("f")
        if f is None or not isinstance(DIRS, (dict, list, tuple)):
            print("??", d); continue
        dx, dz = B_DIRS[f]            # facing: local -z
        rx, rz = -dz, dx                        # right of facing: north (0,-1) -> east (1,0)
        a = d["a"]
        print(d["id"], d["room"], "a", a, "f", f, "stand", d["stand"], "fp", d.get("fp"), {k: v for k, v in d.items() if k not in ("id", "kind", "a", "f", "stand", "fp", "room", "hall", "deck", "slots", "parts")})
        for y in range(0, 5):
            rows = []
            for lz in range(-3, 3):
                row = ""
                for lx in range(-3, 4):
                    x = a[0] + rx * lx - dx * lz
                    z = a[2] + rz * lx - dz * lz
                    b = g.get(x, a[1] + y, z)
                    if isinstance(b, tuple): b = b[0]
                    if lx == 0 and lz == 0 and y == 0: row += "A"; continue
                    if [x, a[1] + y, z] == list(d["stand"]): row += "S"; continue
                    if b is None: row += " "
                    elif b == 0: row += "."
                    else:
                        bd = B.BLOCKS[b] if hasattr(B, "BLOCKS") and b < len(B.BLOCKS) else None
                        sol = bd.get("solid", True) if isinstance(bd, dict) else True
                        row += "#" if sol else "o"
                rows.append(row)
            print("  y%d  " % y + "   ".join(rows))
