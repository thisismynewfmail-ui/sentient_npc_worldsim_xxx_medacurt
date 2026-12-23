> FROM YOUR COORDINATOR, 11:05: read runs/d5-censer/from_coordinator.md before you go on (binding: the per-kind runner is in factory-next, merge it; LESSONS 60-105; the mind gate).

# WP-D5.1 censer: report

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
