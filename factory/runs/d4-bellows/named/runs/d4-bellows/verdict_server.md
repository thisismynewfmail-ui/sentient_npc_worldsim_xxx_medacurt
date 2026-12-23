# WP-D4.4 bellows: server verdict - FAIL

The core is sound: one closed-form rule, blood always returned, player verbs safe under fuzzing. What fails is her side of it (the dry mouth, and her mind at fast clock) and the acceptance run, which was made on an old runner. Not covered: the vital floor over two game days (no suite), a real world run, pictures and client. When proc records are overwritten with junk types by hand (inf, strings), the kind raises errors or returns non-JSON values; I did not count this, because no player message can write there. My scratch worktrees are removed; probes are in runs/d4-bellows/verify/ (p1-p5.py; each needs a tree with tests/kinds from fp/wp31r).

## Findings

### 1. (bug) Everything the Bellows builds on her thirst is dead. The row says body.fed=True, so Devices._feed clamps her thirst to FED_MAX = 0.45 all the time. The 'dry' event (b.thirst > 0.5), the 'my mouth is dry' feeling (> 0.45), body_text's dry-mouth line (> 0.5) and the 0.7 thirst stop can never happen in play. The page and design.md still promise a dry mouth, and 'take water from the vats and every bed's drip fails: they plead'.

* Evidence: test_hollow_kind.py --kind bellows on the current fp/wp31r: FAIL U4 'dry' of mind.events never reached anyone in 19 scenes, nor in 90 s of REACH['dry'] (default seed and 6 other seeds). verify/p1.py: thirst set to 0.58 each second reads 0.45 after each tick. verify/p2.py: cistern satisfaction 0, 0.3, 0.5 and 1.0 for 400 clock s each: peak thirst 0.45, no 'dry' event. devices.py:2768-2770; dev_bellows.py tick, feel, body_text. At satisfaction 0 the pump stops, so there is no drip-fails-while-drawing case either; the most the draw can add is 0.01 thirst a game hour (at half-full cisterns).
* Fix: Drive the dry mouth from what can happen under the fed clamp: the drip's shortfall (sat.water) while she lies there and/or a thirst mark well below 0.45, with the same rule in tick, feel, body_text, scores (plead) and vals. Correct REACH['dry'], the page and design.md to match. Keep the 0.7 stop as a guard.

### 2. (bug) Her event words have only a clock floor and no real-time floor (plan 2.0: 'real-time floors on chatty events, proven at 60x'; handbook 01_server.md trap 8). 'wave' forces mode 'endure' for 2 s, so at 60x it comes every real second and overrides her own mode: an angry woman never struggles.

* Evidence: verify/p5.py, anger and energy held at 1.0: at 1x 47 of 100 s in 'struggle' (3 waves); at 20x 6 of 16; at 60x 0 of 7, all 'endure', with 7 waves and 4 flasks in 7 real seconds. dev_bellows.py tick: every(ah, 'wave', now, 45.0). 'flask' has no floor on its word at all.
* Fix: Add a real-seconds floor (20-40 s, a stamp in n.ahold_rt from H.s.tick_n * 0.05, as the handbook's word()/_ready) to 'wave', 'flask' and 'dry'; keep the flask's log line and crown unfloored. Add a 60x check to tests/kinds/bellows.py.

### 3. (bug) The per-kind acceptance gate is red. The builder's '97 ok, 0 failed' came from an older runner without U4-U7 and U-M. With the current fp/wp31r (7f61f73, 10:05) it is 138 ok, 6 failed. Two of the six are this package's: 'dry' (above) and 'vials', which is offered in no state because the kind's REACH does not bring it on.

* Evidence: FAIL U4 'dry'...; FAIL U6 'vials (loot) is declared and offered in no state'. The same 6 on all 7 seeds. The builder's own log 102153_7719_test_hollow_kind.log ends '97 ok' with no U4/U5/U6/U7/U-M timings. The other four look like the runner's, not the kind's: 'hollow_where' (a dict key read as an fx name, twice; d4-thorn and d4-bloom use the same key) and st.clue written when a panel with locks opens (twice; panel.ensure_clues).
* Fix: Add REACH['verb:vials'] (fill proc.crown and the bank), fix 'dry', and rerun on the current fp/wp31r. Put the hollow_where and st.clue reds in needs.md for wp31r.

### 4. (minor) Back-flushed ichor disappears from the ledger. do_backflush takes the crown's ml straight out of eco.stock and parks it in the tray 'so that they are booked as spoiled' (needs.md point 5), but the stock_spoil:<res>:tray branch only zeroes the tray and books nothing.

* Evidence: verify/p2.py: bank 500 -> 360 on a back-flush of 140 ml with eco.stats unchanged (no 'spoiled', no 'used'). A puncture correctly books spoiled.ichor 150. economy.py sabotage(), 'amt == "tray"' branch. The kind's own check compares only the bank.
* Fix: Book the loss, e.g. through the existing stock_spoil:ichor:session path with proc['yield']['ichor'] = ml (it takes from the bank and books it), or ask the economy's owner to book the tray branch. Correct needs.md point 5 and check stats.spoiled in the kind's test.

### 5. (minor) With one full flask on the crown the player still gets two vials. do_vials lifts min(2, full) flasks, but the effect is fixed at take:ichor_vial:2.

* Evidence: verify/p2.py: crown 70 ml, bank 500: act('vials') ok, crown -60 ml (one flask), bank -100 ml (two vials). The page says 'up to two full flasks, 50 ml a vial'.
* Fix: Give as many vials as flasks lifted (pass the count to the loot, or offer the verb only with two full flasks), and test the one-flask case.

### 6. (minor) The check for the package's own wave scenario, F1(6) (wounds never raise the ichor target), proves nothing. The bed's hive has no units, so the loop that wounds them runs over an empty list, and hive['wounded'] = 12 is a key I found nothing in economy.py reading.

* Evidence: verify/p3.py: bed.hive['units'] is an empty list. tests/kinds/bellows.py wounds(). The behaviour itself reads right: economy._targets computes ichor from Blooms and Spinnerets only.
* Fix: Put real wounded units in the hive (bed.unit(...) with low hp, resting in a niche), assert that there are some, then compare the target and the need.

### 7. (boundary) A thought of hers uses egg wording: 'It weighs what a hen's egg weighs. I think.' LESSONS 15 lists egg(s) as refused, and the M7 scan in test_hollow_minds2.py has eggs? in its reproductive list. It is an innocent comparison, but the word is on the banned list. The lines suite passes because its own word list lacks 'egg' and M7 does not scan kind thoughts.

* Evidence: sentient/hollow/klines/bellows.py THOUGHTS['bellows.flask'][1]; tests/test_hollow_minds2.py SEXUAL regex; tests/test_hollow_lines.py SEXUAL list.
* Fix: Use another weight, e.g. 'It weighs what a full thimble weighs. I think.'

## Checked and right
* Ownership: owncheck CLEAN, exactly the seven files; all 8 commits signed, with the attribution lines
* Row against plan, integration 2.2/2.3, ECONOMY and CONTROLS 4.2.4: numbers, stops, touches, st keys, verbs and classes, dials down only, the sequence, effects
* Ichor and lumen are made once (the settle does not also make them); 35 ml a game hour, 1 lumen per 150 ml
* tick and bg follow one rule: a game day in 1 step equals 1200 steps; five far game days stop at one session (288 ml) and let her out
* Bladder: blood given back on all 9 ways out; blood restored after world -> record -> world -> freed
* med.draw_t stamped near and far; the kind is in the draw budget
* Override, and the release sequence near and far; the drip out of the world is refused and takes no water
* Put refuses under-18s, men and pregnant women (with fp/nopreg); she stays dressed; no intimate part touched
* Controls fuzz: no harm started or intensified in 60 walks and in 250 walks on each of two new seeds; junk verbs, arguments and settings change nothing
* All 6 modes reached at normal speed; line counts and lengths; persona rule
* vals about 0.10 ms a call

## Suites

| suite | result |
|---|---|
| test_hollow_kind --kind bellows (factory-next + current fp/wp31r, wp23, nopreg) | FAIL: 138 ok, 6 failed; same 6 on 7 seeds (2 the package's, 4 look like the runner's) |
| test_hollow_panel --kind bellows; test_hollow_panel; panel_math | pass |
| test_hollow_controls_fuzz --kinds bellows | 2 red, neither the kind's: F-8 on a one-kind run, S4 on the missing economy._fail |
| the same fuzz with the builder's _fail stand-in, 250 walks, seeds 77 and 9001 | only F-8 red |
| test_hollow_castes2 --kind bellows --unit; test_hollow_nopreg | pass |
| test_hollow_chores (scratch merge) | 2 red, green on fp/wp23 alone: the suite expects no named service points and no hand over a footprint; its 0.3 m rule from a held woman passes (0.448 m). The points themselves are the client verifier's |
| test_hollow_registry | 16 red, base 12; the 4 more (live_kinds, draw_kinds, doctrine_wants, prefill_fav) fix the 14 v1 kinds |
| test_hollow_minds2 | 1 red: 'no factory kind is live yet' (base: 1 different red, timing) |
| test_hollow_cantor2, framework2 | 3 and 1 red, the same checks on factory-next (cantor2's are timing) |
| test_hollow_economy | 1 red, its own running time under load; not run on the base |
| test_hollow_lines, words, devices, captive_mind --no-world | pass |
| kind --world, floor2, balance, any real-world suite | NOT RUN: the first three are in no branch I checked; I ran no world suite |
