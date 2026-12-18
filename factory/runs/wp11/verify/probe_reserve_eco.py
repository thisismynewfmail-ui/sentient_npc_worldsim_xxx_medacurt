"""Verifier probe (with WP-05's economy in a scratch tree): a loot verb declared by its effect key alone
(take:lumen_cell:1, no gives=) with the lumen battery at the care reserve - offered?  taken?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
eco = P._eco()
print("economy module:", eco is not None)

class Cell(DV.Kind):
    kind = "vk_cell2"
    label = "V cell"
    slots = 1
    def st0(self, dev):
        return {"on": True}
    def exposure(self, H, hive, dev, slot, n, sm):
        return {}
Cell.controls = P.Controls(verbs=[P.Verb("tap", "loot", label="Take a lumen cell", effect="take:lumen_cell:1"),
                                  P.Verb("cell", "loot", label="Take a cell (gives)", gives=("lumen_cell", 1))])
P.compile_controls(Cell, write_spec=False)
DV.KINDS["vk_cell2"] = Cell()

# reuse the suite's own economy rig if it has one
import inspect
src = inspect.getsource(TP.sec_economy)
print("\n".join(src.splitlines()[:40]))
