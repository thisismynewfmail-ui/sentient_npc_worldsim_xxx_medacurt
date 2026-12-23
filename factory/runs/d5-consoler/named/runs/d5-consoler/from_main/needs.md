# needs.md: d5-consoler

## For everyone
* `devices.lower_end` rounds her new end to a tenth, which can round it UP: an easing then lengthens her stay by up to 0.05 s and I-CARE fails on some seeds (seen on seed 7).
  Floor it first: `lower_end(H, nid, math.floor(t * 10.0) / 10.0)`. Better: floor inside `lower_end`.
* The string `hollow_where` in a kind's module is taken for an fx name by test_hollow_kind U5. Use `H.devices.get(ah["dev"])[0]["name"]`.
* A smoothed number in `work` (hum, flow) fails U8 for every kind whose session is shorter than a game day: she is let go within it, and one long step relaxes differently from 1200 short ones. Publish the wanted
  value and let the browser smooth it.
* A lock's `st.clue` is written only when a panel opens; U6 then sees "a junk verb changed the state", and the model has no clue to show before. Call `panel.ensure_clues(H, hive, dev)` once in `work`.
* Client: whole numbers stored in a smoothed field (`vc ? 1 : 0`) can cost bytes a frame; 0.999 / 0.001 do not.
* An alcove kind should print the 27 cells round its anchor in ITS OWN frame before a model is drawn.

## A. tests/test_hollow_kind.py: FIXED in factory-next (b7de72e5). Nothing left; 0 failures with the unpatched runner.

## A2. sentient/hollow/kindspec.py `_event` (since 20e7e083): MEASURED, new with the merge of factory-next edca05be
* `from ..life.mind import EMOTIONS` inside `_event` makes the import of kindspec load sentient.life and sentient.core as soon as ANY row has `mind.events`. The first such live row is this one.
* Fails: test_hollow_registry "kindspec in a clean interpreter loads nothing of the game but its rows"; test_hollow_cantor2 "purity: alloc in a clean interpreter".
* Fix: the names of the emotions as a constant in kindspec, held equal to life.mind.EMOTIONS by a test (as GAME_HOUR is).

## A3. tests/test_hollow_panel_kind.py (and test_hollow_panel.py --kind): "loot reed never offered"
* The reed is offered only with a voice-reed in the throat, and the suite's scene has none in the tray. The drive needs a tray stocked with what `needs`/`eats` of the row name, or a hook in tests/kinds/<key>.py.
  The act itself is judged by tests/kinds/consoler.py ("the voice-reed can be taken").

## A4. sentient/hollow/panel_math.py `_l_consoler` (a question, not a fault proven)
* "Load on her" is the teaching rate over its maximum, so the gentlest machine of the hive reads "1.00 AT THE LIMIT" in red at its normal work. A word of its own for this kind, or a scale to 0.2, would be truer.

## B. tests/test_hollow_castes2.py (fp/wp23): the generated `collect` check
* It puts one unit of the first tray resource in and expects `collect` to open. `voices` is not in logistics.RIDES, so no belt and no Drone ever takes the reed out of the throat (right, for this kind).
  Skip the check when no resource of the tray is in RIDES.

## C. tests/test_hollow_factory_client.py
* "every holding kind's pose is in HOLD_KINDS": the suite imports poses.js alone; the live kinds' poses register in poses_all.js. It should import that. (Fails for every live factory kind that has its own pose.)
* N-5b: fixed in factory-next. Only the import of poses_all.js is left.

## D. tests/test_hollow_people.py: fixed in factory-next (919cd4f). Nothing left.

## E. tests/test_hollow_minds2.py, test_hollow_controls_fuzz.py
* minds2: "no factory kind is live yet: the MindSpec tables hold only a test's kinds" is no longer true with any live kind; it should take the live rows from the registry.
* Fuzz S4 dies with `economy has no attribute '_fail'`, on factory-next too, so its I-CARE part never judges the Consoler. With `--kinds consoler` the sections that need other kinds find none.

## F. The Carillon's builder
* The call taught here is `med.calls["ward"]`, 0..1.

## G. `consoler:4` stands in a mirrored alcove (MEASURED, seed 1234, medium harvest and large choir)
* File / function: `sentient/hollow/hive2/spots.py`, `consolers()`: `alcove(1, (21, 32, 22, 33), (21, 33), NORTH, (21, 31), "spoke1_w")`.
* What is wrong: every other Consoler alcove is open at local x -1..0, z -1..0 (the effigy's cell is at HER LEFT). This one's anchor (21, 33) facing NORTH has solid wall at local x -1 and the free cell at local x +1:
  the effigy (at her left in CLIENT 6.8, the pose, the panel's words "at her left") would be drawn inside the wall, and the free cell would stay empty.
* Reproduction: `cd <worktree> && $F/plan/bin/hrun d5-consoler light 300 $F/runs/d5-consoler/scratch/alcoves.py` and read the block for `consoler:4`.
* Proposed fix (NOT YET PROVEN by a run): the same alcove with the anchor in its other cell: anchor `(22, 33)`, stand `(22, 31)`, so that the free cell lies at local x -1 as everywhere else.
* Workaround in the kind if it is not fixed: none that is honest (mirroring the model needs a mirrored pose and seat as well). Better fixed in the plan.

## H. The alcove footprints cover only the anchor cell (READ, not run)
* `spots.py`, the alcove at the lung's side: its `fp` holds the anchor cell only, not the effigy's cell at local (-1, 0). Nothing stops another fixture or a walker's path from using the cell the effigy fills.
  Proposed: the footprint of every Consoler alcove = anchor + local (-1, 0).


**NEW, Dec 23 10:58 UTC, binding: read `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/from_coordinator.md` before you report** (the per-kind runner is in factory-next; LESSONS 60-105).

**NEW, Dec 23 11:45 UTC, binding: read the second part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/from_coordinator.md`** (LESSONS 110-138; the machine must visibly make and move its product; `out`/`in`; merge factory-next edca05b).

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).
