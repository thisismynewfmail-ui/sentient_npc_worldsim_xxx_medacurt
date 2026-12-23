# needs.md: d5-consoler (faults in shared code found while reading and measuring f43b66c)

## For everyone
* An alcove kind should print the 27 cells round its anchor in ITS OWN frame (-z facing, +x right) before a model is drawn: CLIENT's sketches put the free cells on the wrong side
  (`runs/d5-consoler/scratch/alcoves.py` does it for the Consoler in one 24 s light run; change the kind name).

## 1. `consoler:4` stands in a mirrored alcove (MEASURED, seed 1234, medium harvest and large choir)
* File / function: `sentient/hollow/hive2/spots.py`, `consolers()`: `alcove(1, (21, 32, 22, 33), (21, 33), NORTH, (21, 31), "spoke1_w")`.
* What is wrong: every other Consoler alcove is open at local x -1..0, z -1..0 (the effigy's cell is at HER LEFT). This one's anchor (21, 33) facing NORTH has solid wall at local x -1 and the free cell at local x +1:
  the effigy (at her left in CLIENT 6.8, the pose, the panel's words "at her left") would be drawn inside the wall, and the free cell would stay empty.
* Reproduction: `cd <worktree> && $F/plan/bin/hrun d5-consoler light 300 $F/runs/d5-consoler/scratch/alcoves.py` and read the block for `consoler:4`.
* Proposed fix (NOT YET PROVEN by a run): the same alcove with the anchor in its other cell: anchor `(22, 33)`, stand `(22, 31)`, so that the free cell lies at local x -1 as everywhere else.
* Workaround in the kind if it is not fixed: none that is honest (mirroring the model needs a mirrored pose and seat as well). Better fixed in the plan.

## 2. The alcove footprints cover only the anchor cell (READ, not run)
* `spots.py`, the alcove at the lung's side: its `fp` holds the anchor cell only, not the effigy's cell at local (-1, 0). Nothing stops another fixture or a walker's path from using the cell the effigy fills.
  Proposed: the footprint of every Consoler alcove = anchor + local (-1, 0).
