# kitd: verdict FAIL (8b904b50)

## 1. bug
A kind whose module does not load can stop the whole Hollow from importing instead of standing as a dead husk (item 5 broken by items 9 and 14). _husk() registers the Husk through register(), which now raises for (a) a live gen-2 row with cap_vol, no cap_h and no session_s on the class, and (b) a row whose rules read dev.p.<dial> when the class has no table. A Husk has neither session_s nor controls, and row['live']=False is set only after register(). The exception leaves load_kinds(), so sentient.hollow.devices does not import. On factory-next the same fault costs that one kind only.

Evidence: sentient/hollow/devices.py register() (the `lost` and `cap_vol` raises) and _husk() ~3855. Real case: fp/kitd plus kspec/bellows.py and dev_bellows.py of fp/d4-bellows, with dev_bellows.py replaced by a raise: importing sentient.hollow.devices ends in ValueError "bellows's session is capped by volume alone..."; the same tree with factory-next's framework imports with 46 kinds. The whole module registers normally. Dial case: runs/kitd/verify/husk_dial2.py prints "load_kinds RAISED zzz's row reads dials its table has not: rate"; volume case: runs/kitd/verify/husk_dial.py. The husk section of test_hollow_kept.py only uses a stand-in row with neither.

Fix: Skip the row checks (dials_read, cap_vol) for a Husk in register(), or set row['live']=False before registering it and exempt husks from the dial check; also guard each _husk() call in load_kinds so that one cannot stop the rest. Add checks to the husk section: a row with cap_vol only, and a row whose chore reads dev.p.<dial>.

## 2. bug
from_coordinator.md point 6 (11:45 and 11:50 UTC, binding, 'SAFETY, BEFORE ANYTHING ELSE THAT IS LEFT') is not done, and the report does not say so, although the builder's own notes.md carries the reminder. (a) lethal_step still asks no temperature; its docstring argues why it need not, which is what (a) told the builder to change. (b) There is no test that a kind's own temp_band and out-of-world time cannot carry her past a hard mark: long_step uses the live kinds' bands only, and its extreme checks accept < 41.0 and > 30.0 C while the hard marks are 40.5 and 34.0. (c) The Vigil's scene (exertion 0.1, warmth 1.37, 476 clock s saved up, 60 x) is not replayed.

Evidence: runs/kitd/verify/temp.py: lethal_step returns None at 42.9 C and at 28.1 C. runs/kitd/verify/vigil_nostep.py (BODY_STEP lifted, exertion 1.0, adrenaline 1.0): 'a body died in a vv despite the vital floor (hyperthermia)', 44.00 C, so BODY_STEP is the only guard. With BODY_STEP in place I found no death: runs/kitd/verify/vigil.py peaks at 37.85 C, and one step from the widest band a row may declare (34.0-39.5) reaches 39.76 / 33.93 C. My _body-only replay at exertion 0.1 was not red on 8ab011a7^ either (only exertion 1.0 with adrenaline 1.0 was), so (c) still needs the real path.

Fix: Let lethal_step judge the worst drift of the step in both directions and return 'heat' or 'cold'. Add tests: the guard with BODY_STEP lifted; the widest allowed temp_band, hot and cold, near and far, one long absence, 60 x; the Vigil's scene shown red on 8ab011a7^. Hold the extremes to FLOOR's hard marks (40.5 / 34.0). Report the point in READY.md.

## 3. minor
Item 3 asks for every way out of a crowned kind to hand the crown over and log it. A woman moved from the loom to a kind without a crown loses it silently: no stock, no log line. The builder names the missing stock in needs.md 4 as the economy owner's, but the code is in devices.py (_put's unhook, put_record's rec.pop('crown')), which is this package's file; it is not listed among the report's deviations.

Evidence: runs/kitd/verify/husk_dial2.py: loom->frame, in the world and out of it: crown False, stock change 0.0. sentient/hollow/devices.py put_record ~2465: rec.pop('crown', None).

Fix: On a transfer from a crowned kind to an uncrowned one use the same path as _crown_off (stock +1, a line in a factory hive's log), with a check in both worlds; or have the coordinator accept the exception and write it in READY.md.

## 4. minor
tests/test_hollow_safety.py sec_acts still judges factory kinds by devices.harm_word, though register() goes by panel.harm_name(verb, class). It turns red as soon as the first of four kinds goes live. wp31s routed the repair to kitd (runs/kitd/from_wp31s.md, runs/wp31s/safety_live.patch); the file reached the folder at 11:55, about when the builder reported.

Evidence: fp/kitd with the rows and modules of carousel, drover, orrery and thorn laid over, test_hollow_safety.py --unit: FAIL no kind declares a player's verb named for harm ([('carousel','lock'),('drover','lock'),('orrery','clamp'),('thorn','drain')]). (A second FAIL there, dev_drover.py touching body parts directly, is the Drover's.)

Fix: Take over the sec_acts hunk of safety_live.patch (its other hunks overlap what 8b904b50 already did); keep the half that proves a harm-named verb becomes the hive's own.

## Checked and sound
- All 10 commits in factory-next..fp/kitd are signed and end with the attribution lines; owncheck CLEAN (6 files); no .pyc and no model names in the diff
- Item 0b: declared looks for new and loaded machines; the 14 first kinds unchanged (hive_v1_pin passes)
- Items 1 and 2 read in code and covered by the blood and absence sections
- Item 3 for freed, rescued, bound, floor, power, gone, admin, capture, in both worlds
- Items 4, 6 (junk fuzz with 'all'), 10 (TOUCHABLE equals the body's non-intimate parts; row, v2 row and class refused), 11, 12, 13, 15 and background.forget
- The new sections are real: test_hollow_kept.py laid on factory-next's code fails in all 14 sections from looks to forgotten
- A wrong row in loom, cradle, frame, maw, berth or echo leaves a stub and the rest imports; a hold and release in a v1 hive gives no error
- Content boundaries: nothing in the diff weakens one; the door refuses a woman takeable refuses unless a device already holds her, which matches decisions.md. The crown and tether doors are on fp/wp23 and the ship's on fp/nopreg, not here

## Tests
- test_hollow_kept (and junk all): pass
- framework2, devices, registry, words, panel, captive_mind: pass
- safety, holds, body_devices, work_devices, minds2, creative, hive_v1_pin: pass
- test_hollow_economy: 1 fail (run time < 3 s), same on factory-next
- test_hollow_background: 12 fail, the same checks on factory-next
- test_hollow_cantor2: 3 fail (timing), the same on factory-next
- test_hollow_controls_fuzz: 1 fail: S4 calls economy._fail, which factory-next does not define; suite not run on factory-next
- husk with the Bellows' real row and a broken module: FAIL: the import of the Hollow raises
- lethal_step at 42.9 C and 28.1 C: FAIL: returns None
- test_hollow_safety --unit with 4 factory kinds laid over: 2 fail: harm words (finding 4), the Drover's own touches

## Notes
Not run by me: test_hollow_growth, test_hollow_ground, hivetwin and the per-kind runner over the 33 packages; for those I have only the builder's report. Probes are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitd/verify/, suite logs in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitd-v/logs/. Verified at 8b904b50. Until finding 1 is repaired, a broken dev_bellows.py would take the Hollow down with it once the Bellows is merged.
