# From the coordinator, Dec 24, 00:00 UTC (binding; newer than everything else in this folder)

1. **There is one line of work now: `factory-next`** (be88ae38 = the owner's `main`; the old trunk `factory` is inside it and is history). BEFORE you go on, merge it into this package's branch: `git merge --no-edit factory-next` in the package's
   worktree (commit or set aside the unfinished edits first; signed; never rebase, never force). Test against it as the base.
2. **`design/dark.md` is binding**: the content rules v2 (section 2) and the speed rules (section 4). Only a real bug or a boundary finding is worth another round; everything smaller goes to later.md in this folder, one line each.
3. Block numbers moved: main's 563 keep theirs, the 14 first machines are 472-485, the factory's 33 kinds 563-595, HOLLOW_SOCKET 596; anything new only behind it.
4. `hollow.takeable` refuses whoever is not dressed (a stand-in needs an outfit; make_npc gives one). Suites that copy web/js take the folders `weapons` and `android` along: `for sub in ("", "hollow", "weapons", "android")`.
5. Never touch the owner's own Breeder files (sentient/sim/breeder*.py, web/js/breeder*.js).
6. Finish: what is green and useful is committed at once, so the coordinator can merge it; do not polish.

## For this package
- The nine stubs take the ids **597 to 605**, appended after the socket (your papers still say 519-527: correct them). The merge conflicts in docs/hollow.md, kindspec.py, kspec/__init__.py, blocks.py, tests/test_hollow_registry.py come from that.
- Deliver FIRST: merge, renumber, the registry suites green, READY.md. Nine builders on eight machines wait for these stubs. Everything else after it.
