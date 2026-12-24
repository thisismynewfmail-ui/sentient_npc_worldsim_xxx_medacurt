import sys
sys.path.insert(0, ".")
import check
from grid import B
h = check.build(1234, "harvest", "small")
for c in [(70, -37, 27), (70, -38, 27), (70, -36, 27), (69, -37, 27), (71, -37, 27)]:
    v = h.g.get(*c)
    print(c, B.block_name(v) if v else v)
for d in h.devices:
    if d["kind"] in ("dynamo", "galvanic"):
        print(d["kind"], d["a"], d.get("fp"), d.get("walk"))
