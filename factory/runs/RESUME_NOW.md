# Where the coordinator stood at the stop of Dec 25, 00:01 UTC. The owner: "stop all subagents for this project for now." READ THIS SECTION FIRST; it overrides everything below it

**Nothing goes on until the owner says so.** All agents, workflows, loops and monitors here were stopped by the owner at 23:41 UTC Dec 24 (container restarted 23:52); the 16 helper sessions got PAUSE at 00:01 UTC Dec 25 (each runs pause.sh and stays stopped until a message that begins with CONTINUE).
The order to go on is the newest full text of Dec 24 23:27 UTC (design/dark.md section 1): finish everything, the Harrow and the Breakers, no bare room.

**Confirmed 00:05:48 UTC:** all 16 helper sessions are idle and saved. Fifteen stopped at 00:02; machine 3 sat in a long foreground command and never read the first order: it took an interrupt and a second order (00:04:45) to stop its agents. At the next PAUSE: look at every machine's list_events a minute later, "delivered" alone proves nothing.
Nothing runs on this machine; factory-next, fp/ways0 (b05e7a68) and this folder are on GitHub.

## A. State
- **factory-next = 3076f61c** (GitHub the same) = the owner's main 02e201de + Murmur, Nerve Junction, Drover's Ring, Lexicon Well, wp16 growth, wp25 decks, on top of what 810b634a had. **9 of 33 kinds are in**: tally, carillon, censer, inmost, yoke, murmur, ganglion, drover, lexicon.
  One uncommitted line in its worktree (tests/kinds/lexicon.py takes WORLD_H from shapes.js; also runs/coordinator_patches/lexicon_world_height.patch): not run yet; run `--kind lexicon`, then commit.
- **main moved on**: b56b3083, then 146c8f93 (the owner merges other work; it is not our business until a wave's push: then merge main and renumber what stands behind it).
- **The hive branch** claude/bold-tesla-5qkxg2 is still be88ae38.
- **fp/ways0 = b05e7a68** (the nine transport stubs, blocks **993-1001**, registered behind the owner's kit and plants by the marker KIT.FIFTH in sentient/world/kit.py; anything newer from 1002). FINISHED by the coordinator: registry, words, panel_math, decks, seams, economy, factory_client, hive_v1_pin,
  saves, kept green. Red without being its fault: growth (time limit under load), kinds shunt/press/litter (the runner judges a stub as if it were live when it is named), cantor2 F2 ("no rest kind is gentler than ganglion / murmur / yoke": comes from the four live answer kinds, look on factory-next too).
  **First thing at CONTINUE: merge fp/ways0 into factory-next, push, tell machines 9-16 that their d7 stubs are there.** Then ways2 (2b4c76d5, farm-8), then ways3 (337d8cd0, farm-3: two small conflicts, resolutions in its interface.md), ways1 and ways4 when they report.
- **Ready to merge as well:** wp26 the aliens' chores d73072d6 (farm-10), d2-somnarium 201cf642 (with runs/d2-somnarium/shared_fix_alloc.patch from d2-somnarium-notes: apply it, its finding 1 is only cured with it), kitm's two late commits 3e10ecec and e80da7ce (farm-6; cherry-pick), nopreg (its tree equals factory-next).
- **The design of the Harrow and the Breakers had only just begun** (no map written): start `F/plan/book2_design.js` with Workflow again (lean version: 4 maps, 4 concepts, composer, 2 critics, settle).
- Not started again since the limit: kits, kitc (fp_packages.js, runs/_in/local_fp.json without ways0), wp10b, wp13, wp18, wp19 (post_reverify.js, runs/_in/local_pr.json), halls T, A, B, C and the router (SendMessage, ids in plan/cloud/agents.json). Their notes from_coordinator_dec24.md say 597-605 for the stubs and be88ae38 for the base: now 993-1001 and factory-next.

- **d4-bloom** (machine 3): repaired, head 9569d9d2, not reported as done: its safety suite and the break-the-code proof were cut off and nobody has looked at its pictures (list in runs/d4-bloom/coordinator_check.md). **Decision for its open question:** rule 6 covers EVERY living captive, the next woman too: emptying the flasks while the bed is free
  must not make it take more from whoever lies in it next. What the bed takes follows from her and its cycle, never from the room in the glass; a full glass runs over into the drain. Goes to machine 3 with CONTINUE. d2-palate: built, failed the browser and picture check. d1-galvanic: repair 2 cut off (a8748810).
- nopreg stays open only for its check; it brings no change of its own.

## B. Tests on the merged state (61ef7b8b and 3076f61c)
Green: registry, saves, hive_v1_pin, hive_gen2, decks, words, factory_client, route, site2, devices, economy, framework2, kinds inmost, yoke, murmur, ganglion, drover, smoke_server on 61ef7b8b. Without a result at the stop on 3076f61c: look at the logs in out/coord/next/3076f61c.
Red, to be worked off:
(read from the logs at the stop, none of it run again: the causes below are what the logs say, not proven cures)
1. test_hollow (61ef7b8b): "a youth of 17.9, a grown-up of 18 and a held woman" = the scene could not be set up (one of the three was not active), so **the adults-only section behind it did not run: get it to run first**; and "its people come into the world (16 of 25 aliens)".
2. test_hollow_people --no-browser: 40 fails, "mode endure", the crowd figure against main's new folk body (machines 10 and 2; the same on a clean export of 3076f61c).
3. test_hollow_panel_kind: drover, I-CARE (its ease and lock against their twins: tone 0.8486 against 0.8). Drover's first-check findings were never confirmed as cured by a second look (nor were ways2's): look closer at drover in the wave's gate.
4. test_hollow_growth: only its time limit (373 s and 270 s against 240 s, loaded machine). 5. kind lexicon: the line above. 6. test_hollow_chores: 2 lines (ganglion's tend), by machine 2.
7. smoke_server on 3076f61c: KeyError 'part' in the owner's own reclamation works (sentient/androids/plant/stations.py:479, by chance; green on 61ef7b8b): not the hive's; tell the owner, do not repair it unasked.
8. tools/hollow_docs.py --check: four generated tables of docs/hollow.md are behind the registry (paste what --out writes) - after every wave's merges.
9. tools/hollow_devices_gallery.mjs line 248 has H = 128: every picture of a kind comes out EMPTY in the 192 high world: take WORLD_H. Before any picture is judged.

## C. News from the helpers not routed yet
- **Boundary (machine 10; dark.md 2, rules 2 and 4):** main's 70ecaba9 paints full anatomy into the base skin of adult women (web/js/folk/body.js, femaleAnatomy), and smallclothes no longer cover it. Whoever the Hollow holds, takes or shows (live, stand-in, dead, grafted, on gallery sheets) must get the plain covered figure, by ONE flag on the
  Hollow's side, with a test; the owner's own feature elsewhere stays as it is. Nobody has checked yet whether a captive can be seen without clothes. BEFORE the Harrow and before any "cloth folded aside". (Told to the owner Dec 25, 00:00 UTC.)
- bootstrap.sh / pause.sh (machine 2): OWN and MINE are built from `cat farm_packages.txt farm_extra.txt`: the last id of the first file is followed by a newline, so its branch is set back to the last pushed state when farm_extra.txt is not empty. Cure: `| tr '\n' ' '`. Check fp/<last id> against `git log -g` on every machine with a farm_extra.txt.
- resolve_kind.py (machine 2) is right only for merges INTO factory-next; for factory-next into a package's branch it would take the stub: continue_message.txt point 3 must not recommend it (or teach it the direction).
- Hives nobody watches collapse between day 1 and 4 (machine 6, kitm's item 3 of for_kits.md; its part D "together" was never written): measure on the assembled factory (wp30).
- For the halls: hub.halls.sight has no sees(deck, x, y, z), so the racks cannot use the halls' sight (machine 3). ways3: never played against a living server, its sounds never heard.
- Room said by the machines: 1 (two, three after the orrery), 3 (one), 4 (two), 6 (one), 8 (two), 10 (one), 14 (two), 16 (more).

---

# Where the coordinator stood at the stop (Dec 23, 13:19 UTC, the owner: "Stop, making sure you can continue with a "continue..."!")

## 0. AFTER the stop (Dec 23, 14:25 to 15:35 UTC): the preview now contains `main`. READ THIS FIRST; it overrides what sections 1 and 4 say about a4d081d5
The owner opened pull request #87 (wip/factory-next -> main), GitHub showed 15 conflicts, and asked: "Just focus on fixng the merge issue so the conflicts are resolved, then stop for now." Done and pushed: **factory-next = 97f41321** (GitHub the same; main 873a2393 inside; GitHub: mergeable, clean). The build itself stayed paused; no helper was woken. **The owner merged #87 at 15:24:19 UTC: main = 4a89bbe2, the same tree as 97f41321; the first part of the factory is on main.**
At "continue...": `git fetch origin main`, then `git merge --ff-only origin/main` in the factory-next worktree (it is main's own history now) and push it to wip/factory-next: main is the new base of everything. The hive branch claude/bold-tesla-5qkxg2 (still e96b79d3) can be fast-forwarded to factory-next, but that brings main in as well: say so to the owner first.
- **Block numbers moved.** main's 563 blocks keep theirs; the 14 first machines are 472-485; the factory's 33 kinds are **563-595**, the socket **596** (blocks.py: HOLLOW_DEVICE_DEFS2 at the very end; kindspec.FACTORY_ID). Nothing may ever be put in front of them. **ways0's nine stubs: 597-605**, appended after the socket (its papers still say 519-527: runs/ways0/{READY,coordinator_notes,doc_delta,interface}.md; branch wip/ways0 has 11 such lines; no other backup branch touches these lines).
- Pins: tests/data/block_ids_v2.json (597 names) instead of block_ids_v1.json; test_hive_v1_pin compares by block name; the small test save (tests/data/save_v1) is renumbered. Saves in the repo do not matter to the owner ("just remove/ignore any saves in the repo if needed"): no conversion of old worlds is written.
- **Every package branch must merge the new factory-next before it goes on** (machines: said in plan/cloud/continue_message.txt; here: kitc, kits, ways0, wp10b, wp13, wp18, wp19, halls). main brought the arsenal (web/js/weapons, sentient/arms), the androids (sentient/androids, web/js/android) and the owner's own Breeder (never touch its files: sentient/sim/breeder*.py, web/js/breeder*.js).
- **New rules in the code, each with a check:** `hollow.takeable` refuses whoever is not dressed (`hollow.undressed`: stand-ins in tests need an outfit, make_npc gives one); `npcs._clothes_stay`: the F6 panel and its drags take no garment off anyone under 18 nor off a woman the Hollow holds; `skin.js` paints an adult's body only over 18 by the age in years, never when the age is unknown (main's gate opened at 4.4 years: serious, told to the owner; the fix reaches main with #87); `cantor._lulled` (a herald's word stops ships, raids and lures; seekers go): it matters once wp30 switches the new hives' loop on; `npcs._birth_held` puts a birth off by a game hour when it is asked for again within a minute; a belt's intake frees only shapes of its own.
- Test suites that copy the browser's modules must take the folders weapons and android along (`for sub in ("", "hollow", "weapons", "android")`).
- Open, minor: web/js/weapons/stains.js column()/there() do not know blocks that are no longer drawn (world.bare); harmless today (only Carillon and Tally have models), look again as more kinds get theirs.
- **Tests on the merged state.** Green (on 8ca1e075, 9b6e6282 or later): smoke_server, androids_client, client_state, collar, collision, compat, creative, hive_v1_pin, labels, llm_settings, motion_client, npc_building_offline, placement, robustness, tools, admin_inventory, hollow, hollow_{biomech, cantor2, decks, devices, economy, econz, factory_client, framework2, kept, lines, logistics, panel, panel_client, panel_kind, panel_math, people, registry, route, saves, shaders, site2, standins, ufo, ufo_client, words}, kinds carillon and tally, town_watch's births section.
  Red on main alone in the same way: test_persistence (three androids 1.3 m off), test_hud on this machine (a 30 s wait after creative mode is switched on; the same 43 checks green on both sides); test_android_kin's part "go" ("and it comes": 2 of 2 runs on main 873a2393 alone); by chance on both sides: test_android_kin's part "folk", test_androids (the press).
  Never run on the merged state (cut short, the owner wanted to stop): android_duty, android_dark, android_errands, f1_touchzones, hollow_{minds2, growth, background, aliens, holds, body_devices, safety, creative, town_watch whole}, hive_gen, hive_gen2, captivity, explorers, fast_travel, map_creative, the weapon suites, display_stand, signs, browser_play, admin_inventory_browser, town_safety. Lists: out/coord/next/listA.txt, listB.txt; `plan/tools/sweep.sh <sha> <workers> <list>` (resumable), `plan/tools/sweep_state.sh <sha>`.
- Other open pull requests of the owner from our backup branches: #86 (wip/farm-6), #80 (d5-consoler), #78 (nopreg), #77 (wp21a), #75 (wp28-b2): unfinished, must not be merged (told to the owner); do not close them without their word.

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
