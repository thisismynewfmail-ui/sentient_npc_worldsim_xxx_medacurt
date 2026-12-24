# WP-18 post-merge FIX (fixer, started 2026-12-23 ~10:50 UTC)

Worktree: .claude/worktrees/fp-wp18-r2, branch fp/wp18-r2 from factory 3756b6c. hrun tag: wp18-r2 (logs runs/wp18-r2/logs). Probes: runs/wp18/fix2/, outputs out/wp18-rv/fix2/.
allow.txt: devices.js, kinds_{fold,works,engine,every,common}.js, tests/test_hollow_factory_client.py, tests/test_hollow_devices.py. NOTHING ELSE.
-> finding 1 (tether.js + tests/test_hollow_ufo_client.py) is OUTSIDE my files: confirm, prove the patch on a scratch copy, hand it over (needs.md + report 'blocked'), do NOT commit it.

## Checklist
- [ ] read: focus, plan 0-0.4/WP-18/4/5, decisions, postverdict (.md/.json), rv/notes, six patches
- [ ] read devices.js, both tests, tether.js, entities.js hold path, standins.js, index.js, player.js pick path
- [ ] F1 filaments (outside my files) - confirm + patch proven + routed
- [ ] F2 wheel seats - confirm, fix, test from REAL blueprints, mutation
- [ ] F3 loom entering/refill - confirm, fix, test through entities.js, mutation
- [ ] F4 broken device keeps stand-ins - confirm, fix, test every holding kind, mutation
- [ ] F5 wall-clock check - confirm, fix, prove green under load and red for a slow frame()
- [ ] F6 two untested behaviours - tests + the two mutations red
- [ ] F7 pick ray + exact note - fix, test, note
- [ ] acceptance: factory_client, devices, shaders(browser), gallery of the 14 (at least memory/dynamo) read; standins, ufo_client, people, panel_client, biomech, words, hud, registry
- [ ] commits signed + attribution; owncheck; worktree clean
- [ ] report.md 'Post-merge fix' section; doc_delta.md; needs.md; postfix_report.json; StructuredOutput
## Log
- 10:46 (after a context compaction) reading done; baselines started: hrun tag wp18-r2 (logs runs/wp18-r2/logs).
- 10:48 baseline (untouched, timed lane 73 s wall, load 53): factory_client 1 FAIL (see below); seats/broken/pick probes: findings 2, 4, 7 CONFIRMED (dynamo 1.90 m off without g, 0 with g, 68 real dynamos all +1/0/-1; stand-ins kept in 5/5 kinds emptied+broken, regrowing clears; player's {origin,dir} -> null, direction form -> dynamo at 3.67 m).
- 10:58 F2 fixed: seats [1,-3],[0,-3],[-1,-3]; suite's layouts from real blueprints (v1 3 sizes x 4 turns live + v2 small live beside the node runs), new section out.crowd (real hub, 96 slots). Suite: all green but the known wall-clock check (F5). factory-next also edits server_geometry's guard line and devices.js (cocoon, layoutOf, pick=dev.pick): keep those lines untouched so the merge is clean.
- Loom baseline (bjk2yyx78) still queued for a light slot since 10:49.
- 11:02 loom baseline read (log 104921_23837_bash.log; $O2/loom_all_base.out, loom_more_base.out, fil2_base.out): F3 CONFIRMED - entering through entities.js 216 of 224 cases over 0.6 px (chitin arms to 1.98 px, halo to 2.48 px, up to 8 frames; head top reaches 2.15 m while she is put in), refills to 3.75 px for 20 frames, broken at release 0.95 px, fps 20-144 all red; settled clear. F1 CONFIRMED - filaments to 3.6 px and more while entering.
- F4 code + check written (uncommitted until its run is green): frozen devices call standins.device at the device's cadence.
- 11:08 committed: 08f028a (F2), 3b83dbc (F4), then F7 (pickDevice) and F6 (origin, row) - all green in one.py's 'all' run. Mutations: mut.py + mutations.py (scratch copies). F5 and F3 next.
- device breaks (server on_block_broken) = its anchor block gone and everyone released: "broken with a woman in it" does not happen on the trunk.
- 11:09 mut.py freezes HEAD when it starts (safe to edit the worktree meanwhile).
- 11:12 F5 committed: whole suite green (rc 0, 84.7 s, load 48; log 110852_26022): best window memory 0.0131 ms vs mean 0.3798 (vine 0.3145, loom 0.0762, cradle 0.0722 in the mean -> the old check would have been red). Remaining: its mutation (a slower frame).
- 11:15 mutations: F2 both halves RED, F4 as-it-was RED, F4 "only a growing one" RED; "only a broken one looked at" LIVED (the growing case emptied before it was frozen) -> suite edited: f2 grows (gr 0.2, 12 frames, occupied) before it is emptied; rerun that mutation.
- 11:22 F3 written (edit_f3.py, edit_f3t.py; uncommitted): KIND.memory waits for `_modelIn(e)` (e.holdM), halo rests at 2.26 m over the chair (arch E: knuckle 2.5, stalk raised, cloud 2.88, pick 2.62), lifted by her head on its way down (plane rule), lens + arm unfold only once worn (v.worn, v.lensK), haloOf().on for tether.js. Suite: out.memoryLive (14 looms x 2 women through entities.js + hub). First run: on her way in / seated clean; 'let go' and 'next' deeper only with unreal distances (1.6 / 2.2 m beside: slid through the chair's outer fingers) -> real stand cells (1 m).
- hrun loom_ab.sh (heavy, queued 11:17) = base trace + new tree probes; trees: $O2/basetree, $O2/tree_f3a.
- chrysalis also in poses.js:366 (comment, WP-19's file) -> notes for the closer.
- 11:37 (after a second context compaction) committed since: 0b93fc6 (F5 in WP-31's words: merges clean with factory-next), 3dbd07a (growing case), da18336 (what a broken device hangs on her joints goes when she does; suite `hung`). F3 still uncommitted (devices.js 77 lines + suite 82 lines).
- F3 measured (loom_ab.sh 11:28, loom_*_{base2,f3a}.out): entering 0 of 224 over 0.6 px (base 216), settled 0, leaving 0; refills/far swaps clear; suite's live test 0 of 56 with the server's stand cells.
- F5 compared on the same 9000 frames at 20-22 % CPU share: mean of 600 over the bound 150 of 170 tries, fastest of six rounds 0 of 170.
- 11:39 F1 patch PROVEN on tree_f1 (f1.sh, log *_f1.sh.log): threads 0.19-0.34 px clear of every head entering + settled (base 1.95-3.64 px deep); ufo_client suite: new check green with the patch, red with today's tether.js, red with each of 4 guards out. To do: save the patch, needs.md.
- fp/clip (dd28af6, on factory-next) ALSO changes KIND.memory (stalk back, HALO_PX 7.0, HALO_UP 8.9, HALO_R0 0.44, HALO_RING turned, arms arched, REST/KN as on the trunk) -> conflict with F3: prepare + prove the resolution on a scratch merge, hand it over.
- fp/wp30 (09b14b2) calls hub.pickDevice from player.js _target with {origin, direction: dir}, 7: F7 stays compatible (both ray forms) -> note 6.
- 11:4x committed F3 (full suite rc 0, 70 ok, log 114214_32156)
- 11:51 pictures read (shots/loom_before.png, loom_after.png; no browser errors): settled as before at 1.50-1.92 m, ring round the head, lens before her eyes; empty: before the ring ran through its own stalk, now clear.
- 11:52 queued: hair1.sh (her hair on the way in, 19 styles), room1.sh (new suite check ring vs the loom's bones, on tree_f3r), all_live.sh, vars1.sh, mut.py. Merge resolution with fp/clip written: $O2/clipmerge/devices.js, tree $O2/tree_clip (to be tested).
- 11:43 F3 COMMITTED dc3d596 (full suite rc 0, 70 ok, 114214_32156). Stalk = clip's lower part + mine above; ring at rest 2.26 m.
- 12:02 all my waiting runs now share jobs (fix2/queue.sh, fix2/jobs/NN_*.sh -> $O2/jobs/*.log, .done): 10 vars (nolift, rise6, both) on tree_f3d; 11/30 hair (new probe p_hair_live.mjs: 19 styles through entities.js); 12 room (new suite check: ring vs the loom's bones); 20-22 mutations (mutate.py); 31 all_live; 40/41 suites of the merged trees.
- 12:12 factory-next moved (3e7bfb4: suite has --kind, heap a kind, frame() = middle of 600 beside a fixed piece of work). Suite conflicts there: 5 hunks, all frame() timing -> rule: the preview's side in each. edit_t2.py (uncommitted, tested on tree_t2 first) moves two places of mine out of its way + adds the ring/bones check + HANG list. merged_trees.sh makes tree_next / tree_clip (clip_resolve.py for KIND.memory).
- 12:55 RESUMED by a new agent (third). State read: branch dc3d596 clean; none of the old waiting runs live. Re-reading brief/plan/decisions, then the diff; then: edit_t2 on tree_t2 -> suite, hair probe, all_live, mutations, merged trees, acceptance, needs.md, report, postfix_report.json.
- 13:0x third agent: worker share_a (light) running jobs: 10 vars, 11 hair, 12 room, 20 mut_a ALL RED as wanted (not carried by her head 1.68 px; rising at the old rate 0.99 px; not waiting 3.61; rest 2.04 1.79; lens out 1.1). The new suite check "halo touches none of the loom's own bones" (edit_t2.py, uncommitted) was RED on the committed loom: the ring's back 12-17 mm into the tips of the two INNER FINGERS (y 1.33, z .66) with a head thrown back (1.60-1.72 m, terror/panic/plead), as on the trunk; not the stalk (61 mm clear). Cure (devices.js, uncommitted): the inner fingers end [x*1.3,1.18,.69],[x*1.4,1.3,.79] (fp/clip redraws them farther back still: its side in the merge).
- WP-19's fix stage is open (runs/wp19/stage.json): it owns tether.js + test_hollow_ufo_client.py -> needs.md routes tether_filaments.patch there; its findings 2 and 4 are cured by THIS branch (devices.js).
- 13:06 committed the ring/fingers step (full suite rc 0 in the timed lane, 58 s, log 130251_23194): room 61 mm everywhere; job 23 (mut_room: old stalk, old fingers) queued. Both thread patches (re-verifier's and mine) are clean on this loom (job 13). "only a broken one looked at" now RED (job 21).
- next: merged_trees.sh -> 40/41 again (timed lane), memory_with_clip.patch, 14 (the sister's independent seam test), acceptance list, needs.md, doc_delta, report, postfix_report.json.
- 13:09 job 14: the sister package's independent seam test (test_hollow_crowd_manager.py): trunk 12 red; this branch alone: seats, wheel, broken/growing devices, a woman still in a broken one GREEN, 8 red = WP-19's own findings (standins, poses, index); with their four patches on top: ALL OK.
- worn() in the suite made a strict boolean (an older devices.js crashed the suite with KeyError 'on' instead of failing it): uncommitted, job 24 re-runs "F3 the loom as it was".
- clip_resolve.py works whichever way round the merge is made; memory_with_clip.patch = fp/clip aa68ef01's devices.js -> the merged one (to be proven by job 40).
- 23:51 RESUMED by a new agent (fourth; Dec 23 23:50 UTC, machine freshly booted, load 0.3). Read: resume_note, from_coordinator_dec24 (merge factory-next FIRST; finish the finding I was in; close), focus, postverdict, dark.md, last_steps, these notes. Branch at 19e93454 + one uncommitted hunk (worn() strict boolean) = keep and commit.
- 23:56 committed the leftover hunk (worn() strict boolean). Next: git merge --no-edit factory-next (be88ae38).
- 00:02 merging factory-next in the worktree (one file with conflicts: the suite's five frame() timing hunks -> the preview's measure, plus my "not timed" guard for drawn kinds). CAUSE of the open finding ("berth" kept in a broken far machine takes 3 pose steps in 30 frames on the merged tree): the preview's _dark() sets dev.acc = 0 EVERY frame of a broken machine, so my frozen call at the far cadence hands the crowd f.dt = one frame, not three: she breathes at a third of her pace, every 12th frame. Cure: that line goes (the frozen path already empties dev.acc at its own cadence).
- 00:12 MERGED factory-next (signed): suites on the merged tree: factory_client rc 0 (71 checks, 33 s), devices rc 0, standins rc 0, ufo_client rc 0. The _dark line went with the merge commit.
