# WP-D5.1 censer: report (after repair round 2)

Both findings of the second verdict were real and are fixed on fp/d5-censer. A woman who leaves the world under the haze now gets her own fear back when she returns, and a capped Censer shows a light at its root for as long as the hive has power. The branch is merged with factory-next ecde7dd. The per-kind runner still has one red line (U-E calm, needs.md 1). The words, economy and safety suites are red with the same failures on a clean export of factory-next.

## Commits of round 2
- e2a1f5b5 (fear given back)
- 0fd43ab1 (the capped light, resin current, port, first-sight words)
- b78790c6 (merge of factory-next ecde7dd)

## Findings
- Finding 1, fear lost when she leaves the world: fixed in settle_on. Her line in proc.eyes is kept while the index says she is alive, and given back at the first beats she is in the world again, wherever she is; it is dropped only when she is dead or gone from the index. I also found that her old share of haze would have come back with her as fresh sedation, so its fading now counts from when it was last on her.
- Finding 2, no light on a capped Censer: fixed. A cap also switches the machine off, which had dimmed the root. While capped, the root's lights and the bones' own light follow the hive's power alone, and the coal's halo moves up to the root once it has gone out at the gills, at no extra draw. The far beacon at the root is brighter while capped. A machine without power, or off without a cap, is as dim as before.
- The devkit gate's 'switched off' line fails if demo.st itself is capped (my scratch copy only): that light is the one asked for here. The committed demo passes.
- Still small and dim: the machine at 70 m, and without power at any distance.
- Not judged: sound by ear, and the hall's own light in the running game.

## Acceptance
| check | result |
|---|---|
| test_hollow_kind --kind censer, default seed and seeds 1-3, after the merge | RED, 1 line: 123 ok, 1 failed, 12 skipped. U-E wants a steady calm line and the Censer makes calm only during a breath (needs.md 1) |
| the new checks for leaving the world (in tests/kinds/censer.py) | PASS: four absences of 30 to 3000 s leave 0.900 of 0.9 each time. On the old server code 3 checks fail (fear 0.900, 0.630, 0.441, 0.309); with only the fading-time line put back, the drowse check fails |
| verify/rv2_world_away.py, real session, after the merge | PASS: her own fear 0.907 is 0.907 again after 400 s away and 400 s back; no errors |
| verify/world.py, real session, before the merge | PASS: a breath, sedation 0.35, panel messages, saved, no errors. Not run again after the merge |
| verify/r2_cap.py (new; the browser's code in Node) | PASS: capped with power, the root's light is 0.74 and its halo 0.56 (before: 0.19 and 0.01); capped without power 0.04; switched off without a cap 0.19 as before; the halo never moves while lit; biggest step 0.2 |
| devkit client gate as committed, after the merge | PASS: 10 draws of 10, 13846 triangles of 14000, 0 bytes a frame |
| devkit client gate at the shelf_n and pens hangs, before the merge | PASS: 13916 and 12424 triangles |
| devices gallery, all sheets, after the merge | PASS, no gate failed; I read the device sheet only (out/d5-censer/r2m/final). The capped sheet comes from a scratch copy before the merge (out/d5-censer/r2/capped): the root's light shows at 30 m by night |
| registry, lines, devices, chores, panel, shaders, panel_client, standins, factory_client, framework2, minds2, biomech, decks, tools, panel_math, site2, creative, route, people, nopreg, saves, panel_ground, kept, captive_mind --no-world, panel_kind --kind censer | PASS after the merge |
| test_hollow_holds | RED once on one line (the slung woman's distance behind the walking holder), then PASS twice in the timed lane; PASS on the factory-next export |
| test_hollow_words | RED, 1 line, the same on factory-next: devices.py:153 uses a forbidden word |
| test_hollow_economy | RED, 1 line (E11, the v1 recording), the same on factory-next. The time limit passes with the new suite |
| test_hollow_safety | RED, 3 lines, the same three on factory-next. 'each refusal is counted' is no longer red |
| test_hollow_controls_fuzz --kinds censer | RED, 1 line: S4 calls economy._fail, which does not exist (needs.md 3) |
| check_mind --kind censer | PASS, before the merge |
| owncheck | CLEAN (6 files) |

## Deviations
None new. Three small things beyond the findings, all in my own files: the resin's current keeps its distance run instead of its pace (the updated devkit gate failed on it), the port is named as `in` for the loading arm (LESSONS 138), and four first-sight lines and three thoughts (LESSONS 131).

---
# Repair round 1 (superseded where it differs)

> FROM YOUR COORDINATOR, 12:05: another binding section at the end of runs/d5-censer/coordinator_notes.md (merge ecde7dd; blocks are no longer drawn).

> FROM YOUR COORDINATOR, 11:45: new binding section at the end of runs/d5-censer/coordinator_notes.md: read it before you go on.

# WP-D5.1 censer: report (after the repair)

Every finding of both verdicts was real; all are fixed on fp/d5-censer except the runner's U-E calm line, whose check does not fit a line made by an event. Fear now comes back when the haze goes, the haze is born at the gills, and the machine holds its budgets in all three real halls with the haze on. One runner line, two safety/fuzz suites and the panel gate stay red for reasons outside my files (needs.md); the 'each refusal is counted' line does come from the Censer being live.

## Commits of the repair
- 17cbdecc (merge of factory-next)
- 8668fdc6
- e6674701
- 32ebe7e5 (merge of factory-next)
- 2146e3e4
- d95706de (merge of factory-next)
- 689b8ed7

## Findings of the two verdicts
| finding | what I did |
|---|---|
| Server 1, from_spec missing | fixed; registry suite green |
| Server 2, PERSONA / PAINS / page title | fixed |
| Server 3, her fear never came back | fixed: the lens is written both ways and given back when the haze goes, she walks out or it is purged; six breaths no longer add up. Mutations (down only, no give-back, raw forgotten, calming lost) turn its checks red |
| Server 4, resin 0.25 an hour | fixed: eats 0.0, target 2.0 under the cap; the two-day use is asked for in needs.md |
| Server 5, runner red | refill and resin lines fixed (REACH chore:refill). The calm line stays red: the check does not fit an event-made line, reported |
| Server 6, sedation after a long beat | fixed: an entry lives at most 60 s |
| Server 7, _how: breath | removed |
| Client 1, heap | fixed: 0 bytes a frame with haze in every hall |
| Client 2, budget in the real halls | fixed: capped body, crack, lever, cord and shutters are one draw; the demo now hangs as in a gallery, haze on |
| Client 3, haze not from the gills | fixed: a scratch check counts 76 births in a breath, none away from a gill, 3 more in the first seconds of its thinning, none after; purged, the haze climbs to the vault |
| Client 4, floating vertebrae | fixed: a cord through a closed row |
| Client 5, looks | fixed: the untouched machine shows the panel's defaults; the light hue reaches ember, veins, root and beacons. The framework's own looks: needs.md 5 |
| Client 6, lectern like a chair | redrawn: hide, cage of ribs, one leaning trunk that hooks the cord |
| Client 7, lantern filament | redrawn: one uneven forked vein before a soft coal |
| Client 8, lost at 30 m by night | better: bone keeps a floor of light and the root has lights that stay when it is capped. At 30 m it reads; at 70 m, and without power, it is still small and dim |
| Client 9, haze cut at 48 m | fixed: it thins between 34 and 46 m |
| Client 10, words without motion | fixed: lever, cord and ribs move at a breath; the lines for crack, purge and brake say what is seen |
| Client 11, cord through rock in the pens | fixed: every vertex checked in a real medium hive, the cord is clear in all three halls. In the pens one toe of the cage and the skirt's edge run into the wall beside the console |
| Found by me | a damaged private record raised at every beat (now remade from what the machine shows; its check breaks each key); a breath with no haze smoked for ever; motors ran on without power; the haze broke the light rule once colour and strength were multiplied |

## Acceptance (logs in runs/d5-censer/logs; last code commit 689b8ed)
| check | result |
|---|---|
| test_hollow_kind --kind censer (factory-next edca05b's runner) | RED, 1 line: 120 ok, 1 failed, 12 skipped. U-E expects a steady calm line; the Censer makes calm only during a breath (needs.md 1) |
| devkit client gate, demo and the three real halls, haze on | PASS: 10 draws of 10; 13846 / 13836 / 13926 / 12414 triangles of 14000; far 4 draws, 13 %; 0 bytes a frame, scene 193 of 256; at rest and dim without power or switched off |
| test_hollow_registry, words, lines, chores, panel, shaders, panel_client, factory_client, framework2, standins, minds2, captive_mind --no-world | PASS on the last merge; two reds on the way (panel's 0.322 ms, chores' maw 0.052 m) passed when run again |
| test_hollow_devices | PASS after a fix: with the newest suite it first showed the Censer's haze stepping 0.416 a frame; now 0.21, another kind's |
| test_hollow_economy | PASS timed on the final commit (2.45 s of 3); three earlier runs were red only on that time limit |
| biomech, decks, site2, creative, tools, route, panel_math, holds | PASS on 32ebe7e5/2146e3e4, before the last merge; not run again after it. creative failed one run of three ('back in survival the Hollow go for the player again') |
| test_hollow_castes2 --kind censer --unit (scratch tree with fp/wp23's changes) | PASS, 53 checks, before the last merge |
| check_mind --kind censer | PASS, 0 failures |
| test_hollow_safety | RED, 4 lines: 3 are on factory-next too (export of 46b0af4b); 'each refusal is counted' comes with the Censer's live verbs (needs.md 4) |
| test_hollow_controls_fuzz --kinds censer | RED, 1 line: S4 calls economy._fail, which does not exist (needs.md 3) |
| devkit panel gate --kind censer | RED, 1 line: 'purge never offered', its scenes have no haze; the runner's U6 proves purge |
| a real session (the verifier's world.py, on 2146e3e4) | PASS: a breath at 0.6 disquiet, sedation 0.35, fear through the lens, panel messages, saved, no errors. The runner has no --world mode, so world() in tests/kinds/censer.py has still never run |
| devices gallery, all sheets | PASS, every automatic gate; out/d5-censer/repair_final |
| owncheck | CLEAN (6 files) |

## Pictures read
repair_final/censer.png and repair_all/panel_censer.png; desk, pens and states (scratch copies: the console close up, the pens' small body, capped, cracked). fx.png and the other panel sheets were made and not read again.

## Deviations
pose_censer.js is not created (it holds nobody; nothing would import it). The resin is paid by the refill, not by the settle. The haze puffs are drawn to about 6 m though the haze reaches 10 m. Reservoir of 24 breaths, canister 4 resin. The body hangs at the hang cell, rooted at the real vault; 0.54 size in the deep pens. The threshold dial also binds the Keeper. st.br carries +0.5 while braked.

---
# The builder's report, before the verdicts (kept for the record; its numbers are superseded)


The Lull Censer is built and its row is live: the ward's unrest wakes its tines, and it breathes a bounded haze (sedation at most 0.35, 0.4 with all else, six breaths a game day, never over anyone weak or not adult). Panel, chores, model, checks and page are done, in signed commits on fp/d5-censer. Its own checks pass on the per-kind and castes runners. Some shared suites stay red: two new lines come from the kind going live, the rest are on factory-next too. It has not been run in a real world session.

## Commits
- feb1e54 Hollow factory: the Lull Censer's row, its breath and its panel (WP-D5.1)
- 55f001b Hollow factory: the Lull Censer's own checks (WP-D5.1)
- 8a682b9 Hollow factory: the Lull Censer drawn (WP-D5.1)
- cb74318 Hollow factory: the Lull Censer's page (WP-D5.1)
- a486ffc Hollow factory: the Lull Censer's checks bring its haze on for the runner (WP-D5.1)
- 2248409 Hollow factory: the Lull Censer goes live, and no Keeper walks to a lever that does nothing (WP-D5.1)

## Acceptance (logs in runs/d5-censer/logs)
| check | result |
|---|---|
| test_hollow_kind --kind censer (runner of fp/wp31r 7f61f73, scratch tree) | PASS: 75 ok, 0 failed, 9 skipped (it holds nobody); seeds 1-3 at 74 checks before the last check was added, default seed after |
| test_hollow_kind --kind censer --world | NOT RUN: the runner has no --world mode yet (unrecognized argument); world(ctx, w) in tests/kinds/censer.py is written and has never been executed |
| test_hollow_castes2 --kind censer --unit (scratch merge with fp/wp23) | PASS after a fix: it first failed 2 checks (the breathe job stayed open after a breath) |
| words, lines, economy, minds2, devices, chores, captive_mind --no-world, panel, panel_client, shaders | PASS on the final commit |
| decks, site2, creative, tools, standins, biomech, route, panel_math | PASS with the row live, before the last server change; not rerun after it |
| test_hollow_controls_fuzz --kinds censer | RED, 2 lines, neither the Censer's code: I-PREFIX finds no release sequence in a one-kind run; S4 stops at economy._fail, which does not exist. The I-CARE parts before it pass; the failed-deck part did not run |
| panel gate (devkit) --kind censer | RED, 1 line: 'purge never offered' (its scenes never have haze). The per-kind runner's U6 does reach and prove purge |
| test_hollow_factory_client | RED, 1 line (arbour's pose), the same on factory-next |
| test_hollow_registry | RED, 11 lines: 10 the same on factory-next; 'live_kinds(): the 14' is new with live=True |
| test_hollow_framework2, cantor2 (A12 timing), logistics, growth, plan_msg, people | RED with the same failures on a clean export of factory-next 4bf2378 |
| test_hollow_safety | RED, 4 lines: 3 the same on factory-next; 'each refusal is counted' is new, because the live Censer's verbs help fill the 500-entry cap of devices.REFUSED (567 measured with the cap folding) |
| test_hollow_floor2, test_hollow_balance | NOT RUN: not in factory-next or on their branches yet |
| devices gallery, all sheets | PASS, no gate failed: near 10 draws of 10 and 13966 triangles of 14000; far 4 draws of 4 and 1858 triangles (13 %) |
| owncheck | CLEAN (6 files) |

Commands: `F/plan/bin/hrun d5-censer <lane> <s> tests/<suite>.py [--kind censer]` from the worktree; the runner, castes suite and base comparison from scratch exports.

## Pictures read
final/censer.png, panel_censer.png, panel_censer_empty.png, together.png; v7/panel_censer_seq.png and fx.png (final's copies not reread); tall and tall2 (the whole Machine tab over a loud ward; tall: Hive, Tamper, Looks); low_cap and crack (patched states); people/hollow_holds.png and hollow_standins.png (the Censer adds nothing there). final/review.md is ticked, with the 30 m and 70 m cells left open.

## Deviations
pose_censer.js is not created: the registry stubs give kinds without a pose no such file and nothing would import it (6 files changed, not 7). Reservoir of 24 breaths, canister 4 resin = 16 breaths. The body hangs at the hang cell, rooted at the real vault, not on the design's 1.6 m chain; a 0.54 body in the deep pens. 26 haze puffs reaching about 6 m, though the server's haze reaches 10 m. Six ribs, not eight. The threshold dial also binds the Keeper. st.br carries +0.5 while braked. The loudest-niches table has 3 columns (niche, name, now) instead of 4. The beacon source writes its own position.

## Notes
Weak points: at 30 m and 70 m by night the model is dark, a faint ember and silhouette with no beacon in the gallery cell; only 34 triangles of margin. The low pens body, capped and cracked states were looked at in patched scratch renders, not by the gallery's own sheets. No run has had the Censer in a real world session. needs.md lists 7 items for others, chiefly economy._fail in the fuzz suite, fx.js exhaling at the haze's end, the REFUSED cap and the registry's count of 14. Also for the coordinator: hush_resin has landed; HDEV_SIGIL has no censer sigil yet.

## Closing (farm 4's coordinator, Dec 23, 23:52 UTC)
The third verdict had one minor finding (REACH entries for the runner); it is fixed in 5b14a37a. factory-next be88ae38 merged (block 566; one conflict, in the page: the package's own text kept). On the merged head: test_hollow_kind --kind censer (stand-in and --world), registry, panel_kind and shaders green; test_hollow_words red with one hit in docs/hollow.md:21, the same on factory-next. Sheets rendered and read: out/d5-censer/final. No fresh verifier looked at the merged head.
