# WP-31 half one (wp31s): verdict on 8f41c825 - FAIL

One finding decides this: the Mimic Glass's sigil, one small function to redraw. Without it the package would pass. For the coordinator, not this package's: factory-next 3076f61c itself is red in test_hollow_people.py (40) and in test_hollow_kind.py for the lexicon; and the murmur prints at every load that its exit[1] asks dev.proc.restless, which the Cantor cannot see. The builder's report says both suites were green on Dec 23; that was true of an older factory-next. test_hollow_safety.py and test_hollow_growth.py were not rerun on this head. Block numbers in the plan and in report.md (485-518) are old: they are 563-595 and the socket after them, and docs/hollow.md has them right.

## Findings

1. **boundary**: The Mimic Glass's sigil reads as a yonic form (dark.md section 2, rule 5: none anywhere). It is on the machine's anchor block, so also on its inventory icon.
   - Evidence: web/js/textures.js HDEV_SIGIL.mimic (line 4420 on 8f41c825, from this package's commit 568c144). Rendered from the branch: out/wp31s-v/icons/mimic3.png (top and side), atlas_0.png row 6, cells 5 and 6. The ellipse has a disc at each tip (y 2.6 and 29.4), which makes it a pointed almond. At the stool's reduced size the seven veil lines merge into two filled halves with one dark vertical slit down the middle. Neither a glass nor a veil can be read. The other 32 sigils and the 13 items are clean. This is a judgement of a picture, not a measurement.
   - Fix: Redraw mimic(sh) only: no discs at the tips, a blunt frame (rounded rectangle or a flat-topped mirror) on a visible foot or bracket, and the thing it is about inside it: a mask's face, two eyes and a level mouth, with the veil as a few level or dotted lines. No line down the middle. Judge it in the rendered 32 px stool textures (tools/atlas_preview.mjs), not at full size. Rerun test_hollow_registry.py, test_hollow_devices.py and test_hud.py.
2. **minor**: tools/hollow_docs.py garbles a chore whose condition is an 'any' rule at the top level: the Twin Yoke's restart chore opens when `a n 'y'`.
   - Evidence: --out on the branch writes: | yoke | restart | wright | 5 s | `a n 'y'` |. rule() walks the dict {'any': [...]} of kspec/yoke.py line 28 as if it were a list, so it reads the letters of the key. The committed page does not have the line yet; whoever closes the wave would paste it in.
   - Fix: In rule(): if r is a dict, wrap it first (r = [r]). Then write the page anew.
3. **minor**: docs/hollow.md's generated tables are behind the rows (kinds 14 lines, state 12, economy 2, chores 14); live kinds stand there as 'planned'.
   - Evidence: tools/hollow_docs.py --check returns 1 on the branch and gives the same counts on factory-next 3076f61c: it came with the merges, not with this package. The registry suite tells it and does not fail, by design.
   - Fix: After the rule() fix, run --out and copy the page, here or at the wave's close.
4. **minor**: runs/wp31s/mutants.py is out of date: two of its 17 mutations can no longer be made, because the Lull Censer they use is live now.
   - Evidence: Log 234119_8236_mutants.log: 'a stub set live' and 'words in a stub' NOT MADE, rc 1; the other 15 noticed. The same two made by hand on shelfward are both caught.
   - Fix: Use a kind that is still a stub (shelfward), or choose the first one that is not live.
5. **minor**: The registry suite's whole-suite time bound has little room and will get tighter as kinds go live.
   - Evidence: Shares in five runs on a nearly idle machine: 144.5, 114.8, 88.3, 137.8, 109.8 of 168. R-11's own share is steady: 45.1 to 59.0 of 84.
   - Fix: Measure it again when all 33 are live; the suite's outer clock may need the same longer fixed work beside it.

## Checked and right

- 8 commits over factory-next (4 of them merges), all signed, all with the two attribution lines; factory-next 3076f61c is fully contained
- What the branch adds over factory-next is 3 files (docs/hollow.md, tests/test_hollow_framework2.py, tests/test_hollow_registry.py); read in full; owncheck clean against allow.txt. The older copy of allow.txt in from_main lacks test_hollow_framework2.py, which was edited at the coordinator's request
- 47 kinds, 23 live, 24 stubs. The generator plans every kind; in 15 plans (5 doctrines, 3 sizes, one seed) no live kind stands in 'reserved'. test_hive_gen2.py checks that a stub's place is not stamped and that 'reserved' is exactly the kinds that are not live. manager.py asks kindspec.live at founding and in grow_device (read, not run)
- Registry suite on a scratch copy: 15 of 17 of the builder's mutations caught as made, the other two caught on shelfward by hand; also a wrong deck and a wet Lavage line in klines/lavage.py
- The new dry-Lavage check: no hit on the Lavage builder's branch (row and words), so it will not turn that package red as it stands
- hollow_docs.py refuses to write inside the repository
- The 33 describe texts, designations and release labels read under the content rules: clean. hush_resin has no use on a person
- check_stubs.py: 21 differences from the design tables, the same number the builder reported and explained; I did not re-derive each

## Tests

- test_hollow_registry.py: rc 0 (and 5 more runs, 0 failures)
- test_hollow_words.py: rc 0
- test_hollow_devices.py: rc 0
- test_hollow_framework2.py: rc 0
- test_hollow_factory_client.py: rc 0
- test_hive_gen.py: rc 0, 154 s
- test_hive_v1_pin.py: rc 0
- test_hive_gen2.py: rc 0, 244 s
- test_hud.py (browser half included): rc 0, 242 s
- test_hollow_background.py: rc 0
- test_hollow_kind.py --all: rc 1: 2239 ok, 1 failed (lexicon, its own check breaks: 'reading mid' of null). Same failure on factory-next: not this package
- test_hollow_people.py: rc 1: 40 failures (crowd figure against live woman for nearly every kind, parts of 5 machines inside her body, lexicon's hand). The same 40 checks fail on factory-next: not this package
- mutants.py: rc 1: 15 caught, 2 not made (see the minor)
- hollow_docs.py --check: rc 1, same on factory-next
