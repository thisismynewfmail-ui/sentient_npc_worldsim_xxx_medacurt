# Verdict: WP-13 + WP-20 (FRAME bundle, fp/wp13 @ 1f1b076) - FAIL (1 bug, 2 minor)

Second verifier, verify-only round after the owner's pause (Dec 19). The earlier verifier's partial notes are kept at
runs/wp13/verify2/verdict_prev_verifier.md (used as leads only; its one lead is confirmed below as finding 1).
Worktree: .claude/worktrees/v-wp13 (detached at 1f1b076). Scratch merge of fp/wp13 into the factory tip 5468239:
runs/wp13/verify2/merged. Base for A/B: runs/wp13/verify/base76 (76526d4). All three removed at the end.
Probes and mutation scripts: runs/wp13/verify2/ (p1_ghost_look.py, p2_v1_parity.py, p3_save_looks.py, p4_v1_records.py,
p5_day.py, p6_inworld_look.py, p7_look_rng.py, mut_v2.py, mut_v3.py, chain_*.sh). Logs: runs/wp13-v/logs/ (head),
runs/wp13-vbase/logs/ (base), runs/wp13-vm/logs/ (merged tree). Dumps: out/wp13-v/.

No content boundary is weakened. The registry refactor (WP-13) is v1-exact by every check I ran. The defects are in
WP-20's looks: one place frees a seat without clearing its look (bug), held women of an existing save never get a look
(minor), and some wired rules have no test (minor).

## Mechanical gates
* 10/10 commits signed (gpgsig) and end with the two attribution lines.
* owncheck --base 76526d4 --head fp/wp13 --allow runs/wp13/allow.txt: CLEAN (60 files: 7 code, 3 tests, 50 fixture).
* Merges cleanly into the factory tip 5468239 (git merge --no-commit --no-ff in a scratch worktree). The worktrees
  stayed clean: no .pyc, no stray files.
* The blocked part is a real plan defect: chunk.py is not in any package's file list (the plan never names it). The
  hand-off patch (runs/wp13/handoff_chunk_hdev_tile.patch) is correct.

## Findings

1. BUG - a freed place keeps, and publishes, the look of the woman who left it.
   G-1 says the look is "cleared at every release". Integration 3.8 says lk = [look | null per slot].
   Only the release paths inside devices.py that the builder edited clear dev["looks"][slot]. Three others do not:
   * manager._heal runs at every load (manager.py:316-319).
   * background.work_one (WP-17, on the factory tip) is the device cursor that beat2 runs.
   Both free a dead or vanished woman's place with `dev["occ"][slot] = None` + `Devices._leftovers(...)` and leave
   her look behind.
   * A bare occ write does the same: devices._act_kept's fallback (devices.py:2696).
   Devices.state() then publishes the look for the empty place, because it builds lk from dev["looks"] without
   checking occ (devices.py:1495). The dead woman's look is also kept in hollow.json.
   Evidence, runs/wp13/verify2/p1_ghost_look.py (logs runs/wp13-v/logs/*_p1_ghost_look.log and
   runs/wp13-vm/logs/*_p1_ghost_look.log):
   * Head: after _heal (both a dead woman and a gone record) and after a bare occ write, occ = [None] and
     state()["lk"] = ['a:f9dfca:624028:3:e070a0:2:3a4a3a:1:6a4a2a:167:0:42962'].
   * Merged tree: background.work_one does the same.
   * Only Devices.work, the path the builder patched, clears it.
   Why the tests miss it: framework2's looks_written skips exactly this case. After freeing occ it sets
   dev["looks"][0] = None by hand.
   No browser shows it today: TILE_V2 is off, and WP-19's standins.js skips empty slots.
   Fix (devices.py only):
   * Clear the place's look at the top of Devices._leftovers (devices.py:1860). Every way out already calls it,
     _heal and background.work_one included.
   * In state(), publish lk[i] only where occ[i] is set.
   * Add framework2 checks that free a place through HollowManager._heal on the stand-in (my probe shows this works)
     and through a bare occ write. Assert lk[i] and dev["looks"][i] are None.

2. MINOR - a woman already held when framework v2 arrives never gets a look while she stays put.
   Looks are written only at put, at put_record, at transfer, and at _update_held's re-occupation (an empty place
   that is hers). Places that already hold her never get one:
   * every held woman of an existing save, which means every v1 hive of every old world;
   * a restored hold;
   * the manager's activation, which writes occ itself.
   state() fills a missing look only from sm["hl"], and old saves don't have it. Her first touch in the world writes
   end_t (session_end) but not her look, even though her live appearance is right there with no record to load.
   Evidence:
   * runs/wp13/verify2/p6_inworld_look.py (stand-in): a woman held in the world with no look, 40 updates later:
     dev["looks"] None, state()["lk"] [None], sm["hl"] None.
   * runs/wp13/verify2/p3_save_looks.py on the real M0 save (log runs/wp13-v/logs/*_p3_save_looks.log): after load
     and 10 s with the player at the gate, all 16 held women are in the world. 0 of 16 places has a look
     (dev["looks"], state()["lk"] and sm["hl"] all empty). errors.counts() is {}.
   Effect: once the chunk hand-off lands, each of these women is drawn as CLIENT 4.1's default stand-in until the
   Cantor moves her.
   Fix (devices.py): in _update_held's first-touch block (devices.py ~2061), if dev["looks"][slot] is missing, write
   self._look_live(n), which also caches sm["hl"]. Add a framework2 check: a hold_in woman with no look has one after
   her first update. Out of the world, caching at taking/prefill stays WP-30's/WP-14's (deviation 2); the hand-off
   should say old saves need it too.

3. MINOR - some rules the bundle wires are not proved by any of its own suites.
   Plan 4.2 requires that a rule's test goes red without it. The builder's 16 mutations are all caught (I reran
   them). The in-process mutations below leave test_hollow_framework2 and the whole test_hollow_registry green
   (runs/wp13/verify2/mut_v2.py, mut_v3.py; logs runs/wp13-v/logs/*_mut_v2.log, *_mut_v3.log):
   (a) Kind.body_at ignores the spec's slot cells (sc). framework2's geometry compares g.sc with body_at, so both
       collapse to the anchor together. A stand-in kind's places all sitting on one cell goes unnoticed.
   (b) put_record's move off the old place keeps the old place's look.
   (c) _update_held's re-occupation writes no look.
   (d) devices.held_flags returns nothing. The registry checks kindspec.flags against the fixture, but not the wiring
       into _update_held (sitting, working, and the faint's rest anim).
   (e) gallery._rested's show gate is swapped for the staff gate. The registry checks REST_MARKS, not the gallery's
       call.
   Two more:
   * Not a gap: cantor._order without the feeders IS caught by the full registry suite.
   * A weak assertion: test_hollow_saves' "published keys only" check is true by construction, since published()
     filters by shown_keys.
   Fix:
   * framework2 should cover: the bodies of a stand-in kind with several places sit on its spec's slot cells;
     put_record from one device to another clears the old place's look; a re-occupied place gets her look; the
     update_held flags through Devices._update_held (loom/memory/echo sitting, loom/wheel working, faint anim idle
     when lying or curled, otherwise unconscious).
   * Add a check of gallery._rested at the show marks.

## Checked and clean
* v1 parity of the registry-driven sites, checked by hand (p2_v1_parity.py), 0 differences:
  * held flags for the 14 kinds: only the echo's sitting changes, as decided;
  * recovery kinds (cradle, berth) for every vital in gen 1; in gen 2, air -> cradle only, per F-3;
  * temp bands are 35.9-37.7 for all 14 kinds in both gens;
  * store, mend and staff-source kinds; feeders = (vine,); CROWNED = (loom, dynamo);
  * the staff gate on a 1,728-case grid around 0.25/0.3/0.8, junk included;
  * the show gate on a full grid around 0.2/0.3/0.5/0.8, including bone 0, None and False;
  * the v1 exits of frame, cocoon, organ, loom, dynamo, cradle, echo and memory on 32,000 seeded women at the marks.
* v1 records: p4_v1_records.py made 1,400 device records with Devices.make (five v1 blueprints at four turns) plus
  their tiles. They are byte-identical at 76526d4 and at head, apart from the new keys.
* One game day of the v1 beat out of the world (p5_day.py: a stand-in hive with every v1 kind, 22 women, Cantor
  moves) ends in an identical state at base and head for harvest, labor, archive and choir.
* I dumped every kind's 22 class attributes at base and head. The only changes:
  * recovery went from bool to dict/None, and every reader only uses its truth value;
  * needs_power and med_drift are now explicit, with their old defaults.
  The echo and maw rows' data is unchanged; only their docstrings changed.
* tests/fixtures/cantor_v1.py's _stock, _staff, _rested and _free_dev are byte-identical to 76526d4's cantor.py, so
  R-11 really runs against frozen code. The berth's 0.15 roll is drawn once: a mutation that rolls first is caught.
* Making a look from a saved record or from a live woman never moves the global random stream (p7_look_rng.py, 31
  records), and the two looks agree.
* Look grammar: look_of_app follows CLIENT 4.1 and matches WP-19's lookOfApp line for line. It uses only clothing
  and hair colours, height, build and the seed. Torso and hips are always a garment colour, never skin.
* The save fixture holds a v1 hive (no gen, 50 devices, 19 captives, 16 held) and one "scar" (n1451). All people
  are adults (youngest 19.0). No device record keeps a private st key. No model names. There are no boundary words
  in its text: burn, sex and hollow_scar are body, census and trauma fields.
* Content: I read every added string. The boundary words in the diff affirm the boundaries ("never the throat,
  nothing at the mouth", "no kneeling", "never a burned mark") or are code (line.strip(), a census "sex" field).
* cage_blame gives v1 exactly 44 + 16 = 60 m, and a v2 hive its reach + 16. Dead hives are skipped as before.
* panel.py's runtime dicts on Devices (sent, holding, traces, logs, lockrt, by_console) are compatible with the ones
  WP-20 now creates in __init__.

## Suites
Head 1f1b076 (wp13-v), 0 fails each:
* light: registry, framework2, devices (Node), captive_mind --no-world, safety --unit, work_devices --unit,
  panel --unit, economy, lines, words, hive_v1_pin, people --no-browser, panel_math;
* heavy: saves (10 s), safety (65 s), body_devices (27 s), work_devices (21 s), holds (50 s), test_hollow (129 s),
  creative (46 s).

test_hollow_aliens is not reproducible at a fixed hash seed, on head or base, and its failing sections are the
known WP-23 residual.
* Head: random hash 4 fails (sections 2 and 5); PYTHONHASHSEED=0: 0; =1: 14 on the first run and 0 on the rerun;
  =2: 6.
* Base 76526d4: =0: 0; =1: 3, then 4 on the rerun; =2: 3. The builder's base run at =2 had 20 fails in sections 2,
  5, 7, 8 and 10.
* Head never failed a section that base does not also fail.
* Section 2's cradle order fails on base too: the Keeper leads her to a fallback Memory Loom on the level below and
  never arrives.

Merged tree, fp/wp13 into factory 5468239 (wp13-vm), 0 fails each: registry, framework2, cantor2, economy,
panel --unit, safety --unit, background (WP-17), saves, test_hollow.

## Notes for the coordinator
* private/set_private/migrate_record/stepped have no production caller yet. v1 records keep no private st key (the
  M0 save has none), so "moved on the first write" is met only vacuously. They are API for WP-21 and the new kinds.
* session_end sets end_t at the first in-world touch for every capped hold, not only old saves: cocoon 48 gh,
  memory and echo 1 gh, and in gen 2 loom and dynamo shifts of 8 gh. Out of the world nothing sets it. Today only
  the panel's monitor and economy v2 read end_t. WP-21's clock should take this over, as the builder notes.
