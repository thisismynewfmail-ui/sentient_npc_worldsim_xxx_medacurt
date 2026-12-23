# WP-D5.1 censer: verdict 3 - FAIL

## Findings
- **minor**: Both findings of the second verdict are fixed. What remains: the per-kind runner in today's factory-next is red on the Censer twice, once in the stand-in mode and once with --world, and both cures belong in the package's own tests/kinds/censer.py. The runner's owner has answered needs.md 1 (event-made lines, commit 3eb53568): the kind's file must now say how to bring its event on. The branch still sits on ecde7dd and its REACH has neither entry.
  - Evidence: Clean merge of fp/d5-censer b78790c6 with factory-next 90af7d5a in a scratch tree. Default run: 'FAIL U-E calm: ... made by an event, then - REACH[line:calm] in tests/kinds/censer.py says how to bring it on' (124 ok, 1 failed). --world: 'FAIL W its chore breathe: refused to n1370 with everything it needs in the bank' (12 ok, 1 failed). There the runner forces only the shown st.dq and proc.pull; the real proc.dq stays low, so limits() rightly refuses the pull. The machine itself is right. With REACH = {"line:calm": _unrest, "chore:breathe": _unrest, ...} in the scratch tree both modes have no failure: calm rose from 0.002 to 0.260 where 0.259 is expected, and a keeper of the real hive did the breath.
  - Fix: Merge factory-next (signed). In tests/kinds/censer.py line 383 add "line:calm": _unrest and "chore:breathe": _unrest to REACH. Run test_hollow_kind.py --kind censer, and once with --world. Close needs.md 1, and 3 (the merged controls fuzz passes).

## Checked, right
- Finding 1 (fear lost when she leaves the world): fixed at the root in settle_on. verify/rv2_away.py: 1.0 after each of four absences (was 0.7, 0.49, 0.343, 0.24). Real session, verify/rv2_world_away.py: 0.999 back after 400 s away and 400 s back, no errors.
- My own attacks (verify/rv3_attack.py): capped, broken, dark or switched off while she is away; back in one step of a day; flickering in and out eight times; 3000 s away and a JSON round trip: her own fear each time. A record whose fear changed meanwhile is carried over in proportion. The 0.7 that rv2_fear.py prints for 120 s away is a second breath over a ward still loud; with the air clear it is 1.0.
- The new checks have teeth: with the old drop rule 3 of them fail, with the old fading rule 1.
- Finding 2 (capped, no light): fixed. With cap and on false, my sheets show a warm light round the root at 30 m and at 70 m by night. In Node: root 0.74 capped with power, 0.04 without power, 0.19 switched off without a cap; biggest glow step 0.2; the halo never moves while lit; same at a pens hang.
- The three repair commits, and all 16 of the branch, are signed and attributed; owncheck CLEAN (6 files); the repair weakened no test; the branch merges with factory-next without a conflict.
- Content boundaries: nothing found in the repair's diff, the new first-sight lines, the page, or the pictures I read.

## Tests
- test_hollow_kind --kind censer on the branch, default seed and seeds 1-3: RED, 1 line: 123 ok, 1 failed (U-E calm)
- the same on the merge with factory-next: RED, 1 line (the finding); green with the two REACH entries. With line:calm alone also green on seeds 1-3
- test_hollow_kind --kind censer --world on the merge: RED, 1 line (the finding); green with the two REACH entries
- devkit client gate: PASS: 10 draws, 13846 triangles, 0 bytes a frame
- devices gallery, all sheets; device sheet with a capped demo (scratch copy): PASS; read the device, fx and three panel sheets, and enlarged crops of the capped one
- registry, lines, devices, chores, panel, shaders, panel_client, standins, biomech, factory_client, framework2, people, minds2, holds, nopreg, saves, route, site2, panel_kind --kind censer, check_mind, on the branch: PASS
- test_hollow_decks on the branch: RED once on a timing line under load, then PASS three times in the timed lane
- words, economy, safety, controls_fuzz --kinds censer: RED on the branch (1, 1, 3 and 1 lines); all PASS on the merge. Words, economy and safety also PASS on factory-next
- test_hollow_factory_client on the merge: PASS whole; with --kind it crashes in the suite itself (NameError: ONLY), not the Censer's fault

## Notes
Not findings. (1) test_hollow_factory_client.py --kind <key> in factory-next raises NameError 'ONLY' in judge(): for that suite's owner. (2) If a woman stood at once in a second Censer's full haze while the first still held her line, she would end at about 0.79 of her own 0.9; the hangs are at least 25.8 m apart (second verdict), so I only made this happen by hand. (3) The merge results are from factory-next 5216302c and 90af7d5a (it moved while I worked): the kind runner's on both, the other suites' on 5216302c. (4) Not run: the creative, tools, panel_math, captive_mind, background and panel_ground suites, and verify/world.py. Not judged: sound by ear, the hall's own light in the running game. I did not open the empty-panel sheet. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-censer-rv3 (crops.png: capped at 30 m top left, at 70 m bottom left).
