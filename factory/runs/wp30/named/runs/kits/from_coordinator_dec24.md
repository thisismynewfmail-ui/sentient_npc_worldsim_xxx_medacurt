# From the coordinator, Dec 24, 00:00 UTC (binding; newer than everything else in this folder)

1. **There is one line of work now: `factory-next`** (be88ae38 = the owner's `main`; the old trunk `factory` is inside it and is history). BEFORE you go on, merge it into this package's branch: `git merge --no-edit factory-next` in the package's
   worktree (commit or set aside the unfinished edits first; signed; never rebase, never force). Test against it as the base.
2. **`design/dark.md` is binding**: the content rules v2 (section 2) and the speed rules (section 4). Only a real bug or a boundary finding is worth another round; everything smaller goes to later.md in this folder, one line each.
3. Block numbers moved: main's 563 keep theirs, the 14 first machines are 472-485, the factory's 33 kinds 563-595, HOLLOW_SOCKET 596; anything new only behind it.
4. `hollow.takeable` refuses whoever is not dressed (a stand-in needs an outfit; make_npc gives one). Suites that copy web/js take the folders `weapons` and `android` along: `for sub in ("", "hollow", "weapons", "android")`.
5. Never touch the owner's own Breeder files (sentient/sim/breeder*.py, web/js/breeder*.js).
6. Finish: what is green and useful is committed at once, so the coordinator can merge it; do not polish.

## For this package
- The merge conflicts in sentient/hollow/cantor.py: factory-next has `_lulled(hive, now)` (a herald's word stops ships, raids and lures; seekers go) in `_launch_plan`, in the waiting missions and in the gate of `_missions_v2`: keep both sides.
- from_kitm.md: 15 founded hives with all kinds live, 6 game days with nobody near: between day 1 and 4 every hive had its women on the floor and every deck failed. That is the heaviest open fault of the living hive; settle with wp30's reports (runs/wp30/) which half is yours.
- alloc.py takes rest_for(k) from the registry, not from the hive; recovery_for(v, gen=1) returns kinds of generation 2.
- Mark every finished item in READY.md the moment it is green: it is merged item by item within minutes.
