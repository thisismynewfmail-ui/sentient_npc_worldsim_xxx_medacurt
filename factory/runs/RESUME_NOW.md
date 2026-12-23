# Where the coordinator stood at the stop (Dec 23, 13:19 UTC, the owner: "Stop, making sure you can continue with a "continue..."!")

Read this after plan/cloud/recover_main.sh has printed its list. The owner's standing orders: work goes on until THEY give the order to stop (given now); a single "continue..." resumes everything exactly; FIRST the finished work goes onto the main
hive branch, tested and mergeable with main; content boundaries in design/decisions.md; at the very end one more push, then stop for their check by hand.

**At "continue...": start everything recover_main.sh prints (4 lines "goes on with": kitc + kits + ways0 with fp_packages.js, wp10b + wp13 + wp18 + wp19 with post_reverify.js; 6 direct agents; 16 helper sessions by continue_message.txt; backup loop; watch), and then do 1.**

## 1. The push to the main hive branch (NOT done yet; first thing to finish)
The hive branch claude/bold-tesla-5qkxg2 stands at e96b79d3 (Dec 19). The candidate is **factory-next a4d081d5** (on GitHub as wip/factory-next): a descendant of the hive branch, so `git merge --ff-only`, never forced; every commit signed.
- **Tests.** Green on 90af7d5a or a4d081d5 (the second differs only in web/js/input.js, two suites and the documentation): 50 suites, test_hollow, creative, ufo, holds, route, site2, map_creative, persistence, collar, factory_client, words among them.
  - *To run (cut off by the stop, never red)*: smoke_server, test_captivity, test_explorers, test_fast_travel, test_hive_gen, test_hive_gen2, test_hollow_aliens, test_hollow_body_devices, test_hollow_town_watch, and test_hollow_captive_mind once more.
  - *To repeat in calm (red only because a 30 s wait or a time limit ran out at load 40 to 50)*: test_hud, test_admin_inventory_browser, test_display_stand, test_hollow_econz, minds2, tools, panel_math, decks, background, growth. test_town_safety's raider scene is luck (the same code was red and green in wp14-r2's six
    runs; the suite is main's own): run it twice.
  - Known and accepted until wp30: test_hollow_ground "days".
  - `F/plan/tools/next_suites.sh a4d081d5 <suite:class:timeout> ...`; results in out/coord/next/a4d081d5/ (rc=143 or 137 there: ended by the stop). Give these runs the machine first, start the packages here after them.
- **Merging with main** (a52843fd): everything merges by itself except two documentation tables, since the documentation package (docz) changed rows that stand right beside rows main has added. Cure (designed, not applied): in docs/README.md leave the row of hollow.md as it is in the merge base and put the factory's
  text into a row of its own after client.md; in docs/testing.md leave the row "python tests/test_hollow.py [seed]" as in the merge base and put what is new in that suite into a row of its own below test_hollow_route.py. Then `git merge-tree --write-tree factory-next origin/main` must be clean.
  main itself is NOT merged into the hive branch (it holds unrelated work of the owner). Build hive + main as a trial commit (`git commit-tree`, never pushed), run smoke_server, test_hollow, creative, hud and some of the rest of the game's suites on it.
- **Restart guide**: plan/RESUME.md is rewritten for seventeen machines; `bash F/plan/sync_kit.sh <factory-next worktree>` puts it with STATUS.md and the tools into docs/factory-build (commit on the preview, just before the push).
- **Look at the real game** (plan/tools/look_live.sh: Tally Spindle and Carillon live, no half-finished machine shown).
- Then: fast-forward R (the main checkout is on the hive branch, clean), check signatures and private text in the diff, push claude/bold-tesla-5qkxg2 and wip/factory-next. Tell the owner what is in it and what is open.

## 2. News from the helpers' last messages (13:01 to 13:20), not routed yet
- **d1-inmost: PASS** at 79f190ca (the third device after Tally and Carillon): merge into the preview; needs runs/d1-inmost/runner_rate.patch (tests/test_hollow_kind.py: a rate the kind declares, 0.125 x flow). Open question: test_hollow_creative failed 5 of 13 runs with the Heart live against 1 of 17 without
  (dev_organ.py:114 adds 0.05 to the alarm when a Choir voice breaks by itself is suspected). Look nit: arteries kink at their joints.
- **v1txt: PASS**, all of it is in the preview. Its hand-off, a BOUNDARY without an owner: the Hush Cradle's texts (describe, panel, persona, pains, lines, icon, docs) still enclose her in a membrane while its model is an open cradle (runs/v1txt/report.md, hand-offs 1): give it to a package (with wp21b's control strings, runs/wp21b/from_v1txt.md).
  fp/v1img's four commits (horns and claws of the opened cocoon) are not in the preview yet.
- **kitm** (farm-6, fp/kitm): time limits by a fixed piece of work in econz, tools, panel_math, background B6, panel and deck suites; its findings for others: runs/kitm/for_<id>.md on farm-6 (integ, kitd, kitc, kitw, wp22, kits, d4-bloom). The heaviest: 15 founded hives with all kinds live, 6 game days, nobody near: between day 1 and 4 every
  hive has its women on the floor and every deck failed (-> kits, wp30, wp29); alloc.py takes rest_for(k) from the registry, not the hive (-> kits, wp22); recovery_for(v, gen=1) returns generation 2 kinds (-> kits); background.work_one lets a NaN clock through (-> integ); 34 shader programs with every kind in
  the scene, limit 32 (-> kitc: 2 from the Lexicon, 1 from the Bellows).
- **kitd** 9fa7728e (farm-2): a rule that reads a dev.st key its st0 does not set is refused at registration; exits that read what the Cantor cannot see are named (murmur's exit[1] is left). Measure the remote-tier beat in calm (25.7 against 23.6 ms).
- **kitp** 1871fc02 (farm-4): the panel's budget by places (panel.values_budget); READY items 25, 26.
- **z6** 0ae591d6 (farm-5) is the final generator by its builder's word ("merge at once, ways1 on top of it"); its matrix is green for small and medium 1 to 6, large 1 to 4; the rest has to run. ways1's step 2 is done at 66f443ce.
- **ways0** d40972a0 here: its READY.md says whether the nine stubs can go into the preview; then tell machines 9 to 16 that the d7 packages can start (until then their restart script says WAITS for them).
- The route notes for the safety rule (a body step of 900 s or more kills by heat, d3-shelfward needs.md 2) must reach wp28 (machine 15), kitd and wp30.

## 3. What each machine told about its own restart
- Machine 1 adds by hand: its reading list for all, and `rounds: 4` for d5-murmur (resume_args.json does not carry them). kitw is closed.
- Machine 4: resumed at re-verify means kitp (its stage was the case the old stage.py read wrongly; repaired 13:22 in plan/tools/stage.py). Machine 9: reports of its packages are in farm-9, not in wip/<id>-notes (recover.sh takes them from there). Machine 16: v1txt needs no further run.
- Cut off in the middle, so no result: thorn's gate of 13:19, z6's matrix, carousel's suites, kitm's gates, wp27's picture tour, wp29's 30-day matrix, wp30's beq.py, wp14r3's town-watch loop, wp21a's fuzz, murmur's growth and creative suites.
- The hall agents here: branches fp/halls (T), fp/halls-a, fp/halls-b, fp/halls-c (set at the stop to the last commit of C's detached worktree art-h3); each worktree (art-h1, art-h2, art-h3) has one unsaved file, kept as runs/econz/other_trees/art-h<n>.patch.

## 4. After that
Trial of wp30 on the preview (fp/cand30, a12c72c6): findings in runs/wp30/from_coordinator_dec23.md. Merges into factory-next go through plan/tools/next_merge.sh; suites on a commit through plan/tools/next_suites.sh; packages into factory in the order of what they build on (runs/STATUS.md, runs/TASKS.md).
On the list of branches to delete when the owner allows it: wip/wp28-b2-b2 (a mistaken double of an old state).
