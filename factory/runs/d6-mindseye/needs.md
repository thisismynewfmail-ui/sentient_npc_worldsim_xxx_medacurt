# d6-mindseye: needs and findings for the coordinator

## For everyone
1. **The session scratchpad is shared by several builders. Use a folder of your own in it.** At 09:53:35 UTC (Dec 23) I (d6-mindseye) ran
   `rm -rf /tmp/claude-0/s/066931837401/scratchpad/tree` believing it was mine. It was **d5-ganglion's scratch tree**, in use by its panel gate
   (its runs of 09:52:55 and 09:53:20; the run of 09:53:49 ran on the tree I had rebuilt, with my edits partly in it: do not trust that result,
   run it again). What is lost: anything written there by hand that was not in d5-ganglion's `draft/` folder. What I did: the tree was unpacked
   again from the same commit (f43b66c), d5-ganglion's own lay.sh had put its drafts back at 09:53:49, and at 09:55 I took out my own files and
   edits. Two files stay from me: `tests/kinds/__init__.py` and `specs.json` (wip/wp31r's, unchanged). My scratch is now
   `scratchpad/d6-mindseye/`.
   Correction (10:06 UTC): at one check after my repair ganglion's own files (dev_ganglion.py, its row, its lines, the KINDS edits) were NOT in that tree, although
   lay.sh had laid them at 09:53:49. I did not take them out knowingly and cannot say what did. d5-ganglion has since moved to `scratchpad/d5-ganglion/` and works there;
   I have not touched the shared `tree` again. I told the main session at about 09:55.

2. **The runner cannot see `body.head_pain`** (tests/test_hollow_kind.py `marks()`, `value_of()`: it is a derived field, no number of the body's JSON), so U2 fails for every
   row that documents it with a rate (mindseye 0.12; lattice's draft 0.1) and U3 never checks its cap. One line in `marks()` cures it:
   `out["body.head_pain"] = float(((j.get("parts") or {}).get("head") or {}).get("pain", 0.0) or 0.0)`. Tried on a scratch copy: U2 then measures 0.1176 against 0.12 and
   all is green. I did not bend the row (an "in" of 0.0 would have hidden it). A headache also raises `body.pain` by about a third of itself: document that too.
3. **`verbs` and `effects` in the row must be written out in full** (as panel.compile_controls makes them), or tools/dump_kindspec.py's output differs from dump(); and a live row
   without a literal `"free": "release"` does not even import.
4. **A `frame()` that grows large boxes the numbers it hands to helpers** (33 bytes a frame here): split it into functions that take only objects.

## Shared code and tests (not mine to edit)
- tests/test_hollow_controls_fuzz.py S4 calls `ECO._fail`, which economy.py does not have (f43b66c): red for every kind.
- tests/test_hollow_factory_client.py "every holding kind's pose is in HOLD_KINDS": it never loads poses_all.js, and lets only stubs pass: red for every finished kind.
- tests/test_hollow_captive_mind.py "every mode is reached" knows no wave kind's scenarios (mindseye.flaw, mindseye.strain): the runner's REACH covers them.
- Suites that count 14 kinds or "no factory kind live yet" (registry, minds2) turn red with the first live kind.

## Disagreements with the stub or the plan
- Row `eats` tools: the stub has 1.0 a game hour with the note "a tool a design"; at 0.15 designs an hour that note means 0.15, which is what the row now has.

## After the repair (Dec 23); nothing here is my file
1. tests/test_hollow_kind.py U-E `tend()`: does the row's chores only. It should also do the hive's common `collect`, or a kind with a tray of one stops at its first piece (mindseye: designs 0, tools 0.051 instead of 0.15).
2. tests/test_hollow_panel_kind.py: a kind's file should be able to set the stage (REACH "verb:<verb>" as in the runner). Without it the verbs that need a drawing, a slate, a tool or a headache are never offered.
3. kindspec.py:958 imports life.mind for EMOTIONS when a live factory row has a mind: test_hollow_registry's clean import and test_hollow_cantor2's purity turn red with the first live kind.
4. test_hollow_controls_fuzz.py:1006 calls ECO._fail, which does not exist.
5. test_hollow_safety.py: `dev["st"] == st0` counts the clue that opening the panel makes as a change. Its refusal count is red with the Lathe live because devices.REFUSED (500 distinct words) is full by then: clear it in the suite or raise the bound.
6. test_hollow_creative.py I-ALARM: `free` on the Lathe needs the whiskers lifted first (the sequence `out`).
7. growth._fault notes a flaw against an id that is no captive (a player's bent line): it should skip the note.
8. The anchor block `hdev_mindseye` is still drawn inside the model's own seat (LESSONS 70, fp/kitc).

## After repair 2 (Dec 23, factory-next ecde7dd3); nothing here is my file
Settled by the merge: items 2 (panel suite), 3 (kindspec's import) and 8 (the anchor block) above.
Still open: 1, 4, 5 (its first half), 6, 7.
1b. test_hollow_kind.py U-E for a kind whose piece takes longer than a session (mindseye: 6.7 h against 3 h) and whose Drone brings what it eats: (a) empty the tray in tend(); (b) count
    the drawing under way (eco.study.designs_p) or whole pieces plus it; (c) count what a chore's `needs` brought (bed.chored) less what is left of it as eaten; (d) judge the first hour, or take the
    half hour between two women out of the span. With (a) to (c) done by hand: 0.1500 in the first hour, 7.869 designs for 7.869 tools in 61 h.
9. tests/kinds/__init__.py woman(): with a REACH "woman" the extra fields given for a prospective woman go through her.set() afterwards, and `sex` is refused there (G4 breaks: KeyError 'sex is no field').
10. test_hollow_factory_client.py --kind <one kind>: 'the renderer's own at most as much a device' fails for any single kind (loom, cradle too): a fixed cost divided by one device.
11. For everyone: the settle charges `eats` for whole beats. A kind that works for a part of a beat (a session's end, a rest) overpays, by up to 60 % at 120 s beats. Pay for what was made with ECO.draw
    and leave a tiny `dev["pend"]` so that the settle still writes `sat`.

## Repair 3 (Dec 23, merged with factory-next be88ae38)
12. devkit `demo/look/_mods.py` copy(): takes only web/js and web/js/hollow, so check_fit.py stops with "Node: no such module .../weapons/npcweapon.js" on every tree with the new factory-next.
    Fix: the loop over ("", "hollow", "weapons", "android"), the import pattern `(?:[a-z_]+/)?[a-zA-Z_0-9]+`, and os.makedirs of each folder. Tried on my own copy: check_fit and check_pose give 0 failures.
Settled: items 1 / 1b (U-E: the row says 0.0 now) and 10 (the client suite for one kind passes).

## Repair 3, second half (Dec 24-25, merged with factory-next 3076f61c); nothing here is my file
13. **tools/hollow_devices_gallery.mjs line 248 still says `const H = 128`** (the world is 192 high): every kind's sheet shows only the bare anchor block, draws 1, tris 12, and the tool still
    exits 0 ("gates failed" stands in its text only). Fix: `const H = 192` (or WORLD_H from web/js/shapes.js), and an exit code when a gate fails. Tried on a copy: all gates pass.
14. devkit `demo/client/check.mjs` line 28 and `demo/look/_device.mjs` line 23: the same `H = 128` ("Cannot read properties of null (reading 'mid')"). `demo/client/run.py` line 65 also takes only
    web/js and web/js/hollow: glob `js/*/*.js` as well (weapons, android, kit). `demo/look/_mods.py`: item 12, with "kit" too. With these on my copies: run.py, check_fit, check_pose all 0 failures.
15. tests/test_hollow_people.py "the crowd's figure within 2 cm of the live woman" is red for EVERY kind on factory-next (about 150 to 370 mm; bloom, lexicon, tally's neighbours and the stubs alike):
    person.js's body changed with the owner's main, the crowd's figure (standins.js) did not follow. Near and far figures of all machines differ until it does.
16. tests/test_hollow_controls_fuzz.py measure(): reads the procedure flags BEFORE the exposure; the panel's monitor (panel._measure) reads them after it. A kind that refreshes its flag in exposure()
    can show a false "started". Its walks also run on an empty hoard, so a machine that eats is never judged at work: stock what the row eats.
