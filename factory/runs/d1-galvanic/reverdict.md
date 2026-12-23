# Re-verdict round 2: d1-galvanic at 842bd993: FAIL

## 1. bug
Fit (client verdict 7) is still not fixed, and the reason given for declining it is gone. The square seat hull still cuts through a long skirt at every seat. The repairer declined it because the world draws a solid 0.625 m cube there; factory-next no longer draws that block (ead6726, from_coordinator item 9), so the seat is the model's own. Merging now turns a shared suite red that is green on factory-next.

Evidence: Tree: factory-next d219a82a + 842bd993. test_hollow_people.py --no-browser: FAIL twice, 'nothing of galvanic inside her body or through her skirt, at every seat (8)'; base passes. It names chitin at back and side of the skirt (1.50 m, long skirt, endure), e.g. (-7.33,0.42,0.11), and at seat 2 sinew 3.1 cm into the upper arm and 2.6 cm into the forearm (1.50 m, broad, struggle). check_fit.py: 128 cm2 side, 105 cm2 back. The hull is the 0.33 m HULL sweep in kind_galvanic.js parts(), whose comment still says the block is drawn under it.

Fix: Merge the newest factory-next. Replace the hull by a waisted, ribbed bone stalk with roots under a fitted pad, so the skirt hangs clear; lower or narrow the cushion's inner end for a broad 1.50 m woman in struggle. Remove the outdated comments, the report's and the page's claim. Accept with check_fit and test_hollow_people green.

## 2. bug
Refusing (client verdict 9) shows only on the first woman who refuses. When two or more hold their cells open, all but the lowest seat keep their palms on the plates and their heads as in endure, though their own mode is `open`; the panel's table calls them 'drawn on'.

Evidence: Line.who is the first opener; _show clears only that seat's bit in st.cells; hx() derives `off` from that bit; pose_galvanic.js scales hands and head by `off` even in mode `open`. verify/rv2/p_second.py, 6 seeds x 300 s with real minds: rested women 1229 s with a refuser, 532 s of them with two or more; at the first second of seed 0 all eight are in mode open and the tile's cells are 0b11111110. sheets/rv2/s2.png cell 1: every woman was given mode open, only seat 2's hands are in her lap, the neighbour's stay on the plates.

Fix: Drive her hands from her own will: send it in snap() (opener(ah)) or use h.m === 'open' in hx, eased as now. Let the panel's table and word name every opener. Add a check with two openers.

## 3. bug
Sharing (client verdict 9): she often turns to the wrong neighbour. The server helps the neighbour of lower exact quality and, of equals, the more tired one; the client guesses from st.q, which is rounded to 0.1, and takes the left one on a tie. Then she leans to one woman while the panel names, and the relief reaches, the other.

Evidence: verify/rv2/p_lean.py compares Line.help with hx()'s rule on the live tile, seconds in which an inner woman shares over 0.3: equal stamina 194 right, 106 wrong; stamina spread 0.3-0.9: 222 right, 29 wrong. Example: seat 3 helps seat 4 (strain .43 against .43, q 0.7 all round), the client turns her to seat 2. The kind's own check uses only qualities 0.1 or more apart.

Fix: Send the side from the server in snap() (the first verdict asked for exactly this) and let hx only ease and mirror it. Check it with tied and nearly equal qualities, both row directions.

## 4. bug
The looms and the deck bank (server verdict 2) are still a regression of going live. The repairer traced it, tried two changes to alloc.py and handed it over; nothing is decided or merged. Not in this package's files.

Evidence: test_hollow_ground.py, one run each on current factory-next with and without the String: 8 FAIL lines against 6. Medium harvest: looms 0 of 37 looks (base 5), lowest bank 0.19 (base passes that line). Medium archive: bank 0.25 (base 0.50), wheel 10 of 37 (base 16), looms 0 in both. Small labor: looms 14 (base 23, passes), wheel 11 (base 10).

Fix: Coordinator: give it to the allocator's or balance owner (runs/d1-galvanic/alloc_floor.patch is a start, but costs the harvest bank) or record the acceptance; then re-run test_hollow_ground.

## 5. bug
The coordinator's binding points of 11:45 and 12:05 UTC, which the verifier is told to check, are not done and not mentioned in the repair report: LESSONS 138's `in` and `out` points on the KIND, the coordinator's look at the pictures (4 points), and the newest factory-next.

Evidence: kind_galvanic.js has no `in:` or `out:`. sheets/rv2/s1.png 'cord over cowls': the light is still straight flat bars with gaps at the bends and no clips; the cowls are smooth from near apart from thin ribs; between spine and wall no cables or discs were added ('behind'). The seat has pale roots now, but no light. The branch base is edca05b, not ecde7dd or later. grep finds none of these points in notes.md, report.md or needs.md.

Fix: Merge factory-next; add `in` (the brine funnel) and `out` (the lumen cell at the pile), clear of the women; make the cord's light one bent run with a bone clip at each corner; ribs, seams or a torn edge on the cowls; cables or insulators behind the spine; a pale line at the seat. If a point does not suit this kind, say so with the reason.

## 6. minor
A loose end is left (client verdict 6): the brine funnel hangs in the air in front of the middle column, its stem a cut tube ending 0.3 m over the floor, joined to nothing.

Evidence: sheets/rv2/s3.png, both cells. kind_galvanic.js: latheX from y 0.86 to 0.3 translated to z -0.36, while the column stands at z -0.12 and no part joins them.

Fix: Carry the funnel on a bone bracket from the column and run its stem into a gutter or root that visibly feeds the cushions; that also shows the raw thing going in (LESSONS 137).

## 7. minor
Near and far now differ much more in what refusals cost. The repair is right that a refusal lasts, but the row's far constant (open 0.03) was left alone, so the String gives far less while the player is near.

Evidence: Stand-in hive, real minds. Newly seated 'rested' women over 5 x 600 s: output/possible 0.43 now, 0.87 with the server file as it was before the repair; far 0.97. verify/rv2/p_time.py by game hour: 0.10, 0.06, 0.30, 0.43, 0.50, 0.62, 0.64, 0.72; with the hive's calm (hush 0.3, calm 0.9): 0.44 rising to 1.0; 'calm' women 0.96 overall. Not measured in a real hive, where the Cantor also moves refusers.

Fix: Measure it in the per-kind runner's real session or with the Cantor's notes acting, then set `mind.bg.open` (perhaps by her days held) or the `open` score so near and far agree, or have the coordinator record the difference as wanted. State the number on the page.

## 8. minor
One rule of the refusal has no check: freeing the refuser must leave the string dark for an hour. The page states it; only the bridging path is tested.

Evidence: With `pr["quiet"] = QUIET_H` removed from on_free the kind's own section stays green (96 ok, 0 failed). The rule itself works today: p_edges.py quiet gives 0.0 five seconds after she is freed.

Fix: In tests/kinds/galvanic.py free a woman in the middle of her refusal and assert power 0 now and more than 0 after an hour.

## Checked and right
- Server 1: a refusal lasts. p_opener2.py: 84 refusals, median 10 s, 84 notes, no drop to herself, same as the control; also with two and with eight angry women no opener is ever sent drop. Mutation red.
- Server 3: energy debt paid on return (0.247 after 8.24 game hours), survives JSON, junk debts are cleaned. Mutation red.
- Server 4: water 0 stops the string, half water halves it, hysteresis 5 % / 30 % holds. Mutation red.
- Server 5: no restart chore while the switch cannot catch; it opens when seeded.
- Server 6: on current factory-next most of the shared suites are green with the String live; one stays red (tests).
- Client 0 (pos), 1 (empty string), 2 (broken), 4 (switch open), 11 (power 0): fixed, seen in my own renders and in the checks; mutations of pos and of the stop value are red.
- Client 3: cable and arc colours work (red cable rendered; the kind's check covers both).
- Client 5: the arm carries the cushion, forearms and hands rest on it. Client 6: arms, tail, claws, pile foot and root are joined (the funnel is not).
- Client 8: roots, ribs and a bone arm near her; better, the seat hull is the weak part (first finding). Client 10: beacon and pick at the pile's end only, by the kind's check. Client 12: read as fixed in the row ('Bears'); not opened in my own panel picture.
- All 15 non-merge commits and the merge 118b0763 are signed; the attribution lines were read on the six repair commits and are right. owncheck CLEAN, 7 files.
- Content boundaries in the diff text, the lines and my pictures: nothing found. Women clothed, upright, neutral; nothing wet; no light in or on her; service points on the middle column only.

## Tests
- test_hollow_kind --kind galvanic: branch: 176 ok, 5 failed (as reported). On factory-next + branch: 218 ok, 1 failed (U-E power 0.42 for 0.6: the runner's woman has stamina 0.5; needs REACH['U-E'])
- test_hollow_kind --world (merged): FAIL 2 of 13: the panel does not open from the row's own stand, and so no release was offered. panel._near measures to the anchor, seat 1, 8 m from the stand (OPEN_R = USE_R + 1). Hall generator and panel, not this package's files
- test_hollow_people --no-browser: FAIL on merged (twice), pass on base: first finding
- test_hollow_ground: FAIL: merged 8 lines, base 6
- test_hollow_work_devices: FAIL 8 gallery lines on merged, base pass; needs.md 17 blames the suite's choice of woman, I did not re-prove that
- test_hollow_panel_kind: merged: only the time line (0.3 ms) fails, in 5 of 6 runs (machine tab 0.32-0.40 ms, one run 0.249) on a loaded machine; tally, carillon and cradle passed beside it at 0.02-0.19
- test_hollow_controls_fuzz: merged pass; branch alone 6 failed, as reported
- test_hollow.py: pass on merged and base
- registry, devices, chores, minds2, safety, captive_mind --no-world, words, lines, standins, economy, panel, panel_client, panel_math, econz, decks, cantor2, factory_client, seams, biomech: pass on merged
- test_hollow_shaders, device gallery (browser): pass on merged
- test_hollow_saves: merged 1 of 4 failed (11 let-go women up to 38 blocks from the gate), base 0 of 4; intermittent, cause not found
- test_hollow_holds: merged 2 of 4 failed (sling distance), base passed its one run; same intermittent line as in the first verdict
- test_hollow_background: 4 FAIL lines on both trees, all timing under load
- check_mind, check_pose, check_fit: 0, 0 and 1 failure (skirt)
- mutations of the kind's checks: 6 of 7 red (opener told, no debt, no water, pos, stop, share side); freeing a refuser: not caught

## Notes
Most of the first round is fixed at the root. For the coordinator: (1) in the real session the String's panel cannot be opened from its stand, and with acts allowed only within 9 m of seat 1 the far seats look out of the player's reach; panel._near should measure to the nearest place, or coil() should put the stand nearer; needs.md 10 already asks for another stand, for another reason. (2) The panel's machine tab is near its 0.3 ms limit; the String's Line is read once a pass, so a quiet machine must decide. (3) With dry gutters or in the dark hour after a refusal the cord keeps a dull standing light although the panel says it lies dark: a nit. Merged = factory-next d219a82a + fp/d1-galvanic 842bd993, a tree of my own; the merge is clean. Factory-next has since gained 90af7d5a, not tested. Sound was not heard; the game itself was not run in a browser. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/verify/rv2/ ; pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/sheets/rv2/ .
