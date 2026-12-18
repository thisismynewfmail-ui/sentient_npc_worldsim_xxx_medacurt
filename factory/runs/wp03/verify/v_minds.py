"""Verifier probe: the rows' MindSpec lines against every captive_lines key of the kind (both ways), the maw's lines,
the will readers, the PAINS/P_DEVICE text the rows point at."""
import sys
sys.path.insert(0, ".")
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K
from sentient.hollow import captive_mind as CM
from sentient.hollow import captive_lines as CL
for k in K.BLOCK_ORDER:
    m = K.SPECS[k]["mind"]
    if not m:
        continue
    pre = m["line_kind"] or CM.LINE_KIND.get(k, k)
    lines = {x.split(".", 1)[1] for x in CL.LINES if x.startswith(pre + ".")}
    thoughts = {x.split(".", 1)[1] for x in CL.THOUGHTS if x.startswith(pre + ".")}
    row = set(m["lines"])
    print("%-7s prefix %-6s row %2d  LINES %2d THOUGHTS %2d  missing-in-row %s  extra-in-row %s" % (
        k, pre, len(row), len(lines), len(thoughts), sorted((lines | thoughts) - row), sorted(row - (lines & thoughts))))
# other line keys that name a kind but not by its prefix (e.g. maw_feelers, choir_store)
kinds = set(K.BLOCK_ORDER) | {"wheel"}
odd = sorted(x for x in set(CL.LINES) | set(CL.THOUGHTS) if "." not in x and any(x.startswith(k + "_") for k in kinds))
print("kind-named keys without a dot:", odd)
print("PAINS:", {k: CM.PAINS.get(K.SPECS[k]["mind"]["pains"]) for k in ("maw", "echo", "memory", "organ")})
