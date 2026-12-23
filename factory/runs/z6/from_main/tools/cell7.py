import os, sys
os.environ["Z6_ROOT"] = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vtool as V
sys.path.insert(0, os.path.join(sys.argv[1], "tools"))
import hive_plans as HP
B = HP.B
print({k: v for k, v in HP.GLYPH.items() if v in "yY#"})
for v in (0, 2, 7):
    h, plan, spans = V.build(v, "medium", "harvest")
    print("== variant", v)
    for d in plan["devices"]:
        g = HP.GLYPH.get(d["kind"], "?")
        if g == "y" or g == "Y":
            print(d["kind"], d["id"], "a", d["a"], "f", d.get("f"), "sc", (d.get("sc") or [])[:4], "bays", d.get("hall"))
