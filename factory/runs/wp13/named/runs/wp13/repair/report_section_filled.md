## Repair round (Dec 19, after the second verifier's FAIL: 1 bug, 2 minor)

Worktree `.claude/worktrees/fp-wp13`, branch `fp/wp13`, from 1f1b076. Repair scratch: `runs/wp13/repair/` (the
verifier's probes and mutation scripts copied from `verify2/`, my own `mut_repair.py`, the chains and their `.out`);
logs `runs/wp13/logs/` (head), `runs/wp13-rm/logs/` (the merged tree), `runs/wp13-al/logs/` (the aliens comparison).

### Commits (4, all signed, both attribution lines)

| sha | subject |
|---|---|
| c9944fa | WP-20 repair: a freed place never keeps her look; a held woman's first touch writes hers |
| e835158 | test_hollow_framework2: the in-world look checks report each failure (no KeyError on an old record) |
| 88ba693 | test_hollow_saves: the old save's held women get their looks; an old record's st is shown whole |
| 2aecf38 | WP-13/WP-20 repair: the bundle's wired rules proved through their own paths (verifier finding 3) |

### Finding 1 (bug): a freed place kept, and published, the leaver's look - CONFIRMED, FIXED
* Confirmed on 1f1b076: `p1_ghost_look.py` - after `HollowManager._heal` (a dead woman; a record gone) and after a bare
  `occ` write the freed place kept her look and `state()["lk"]` published it (GHOSTS a_heal, a2_heal_gone,
  b_bare_occ_write); only `Devices.work` cleared it. On the merged tree `background.work_one` did the same.
* Root: the clear was attached to the release paths the builder edited, not to the one way out they all share. Fix
  (devices.py): `Devices._leftovers` - which `_let_go`, `release_record`, `put_record`'s move, `Devices.work`,
  `manager._heal` and `background.work_one` all call after freeing a place - takes the place's look off first, only if
  the place is free or still the leaver's (never another woman's); the four per-caller copies are gone (one rule).
  `state()` publishes `lk[i]` only where `occ[i]` is set, and clears a look a bare write left on a free place (the
  saved record too).
* Proof: on the pre-repair code plus the new framework2 the bare write, `_heal` (dead) and `_heal` (gone) checks FAIL; on
  head they pass. `p1_ghost_look.py` on head: GHOSTS []; on the merged tree (factory 683a3f2 + fp/wp13 2aecf38):
  `c_background_work_one` ghost False, GHOSTS []. framework2's new checks: a bare write; `_heal` for a dead and a vanished
  woman; put_record from one device to another; `_leftovers` for someone else leaves the occupant's look; the background
  cursor (runs where `background.work_one` exists - green on the merged tree, a printed skip on this branch). Mutations
  MR1 (no clear in `_leftovers`: 5 checks red), MR1b (clears whoever holds the place), MR2 (state() publishes/keeps a
  free place's look): CAUGHT.

### Finding 2 (minor): a woman already held when framework v2 arrives never got a look - CONFIRMED, FIXED (in the world)
* Confirmed on 1f1b076: `p6_inworld_look.py` - a hold_in woman with no look, 40 updates later: looks None, lk [None],
  sm.hl None; `p3_save_looks.py` on the M0 save: 16 held women in the world, 0 with a look.
* Fix (devices.py, `_update_held`'s first-touch block): her live look (`_look_live`, which also caches `sm["hl"]`) is
  written on her place when it is missing or differs (a stale cache: her clothes changed since), with a `touch` so the
  tile is pushed. The re-occupation path already wrote it (now proved, finding 3).
* Proof: framework2 - "her first touch ... writes her live look ... and caches it" and "... replaces a stale look" FAIL on
  the pre-repair code, pass on head; test_hollow_saves on the real M0 save - "every held woman of the old save in the
  world: her look on her place after her first touch" 0 of 16 (FAIL) on the pre-repair code, 16 of 16 on head, and "no
  free place shows a look". `p6`: NO LOOK False; `p3` style check now inside the suite. Mutations MR3 (no write at the
  first touch) and MR3b (a stale look kept): CAUGHT.
* Out of the world (not changed here, as the verifier proposed): an old save's held woman who never comes into the world
  keeps a null look until she is moved or activated - no record is read for it (G-1: "out-of-world puts load no
  record"). The manager's taking and prefill writing `sm["hl"]` (WP-30/WP-14, builder deviation 2) must also cover the
  held women of old saves (e.g. once at load, from their records) - in the hand-off below.

### Finding 3 (minor): rules the bundle wires were not proved by its own suites - CONFIRMED, FIXED
* Confirmed on 1f1b076 (`mut_v2.py`, `mut_v3.py`): MB1, MB4, MB6, MB7, MB9 MISSED - and MB5 (the let-out reading v1 rows
  in a v2 hive) MISSED in the verifier's own run though not listed; MB2, MB3, MB10 CAUGHT.
* New checks: framework2 geometry - a stand-in kind's bodies on its slot cells (304 bodies, 52 multi-place devices spread
  over their cells; MB1); held_update - `_update_held`'s sitting/working flags and the faint's anim for every v1 holding
  kind (loom, memory, echo sit; loom, dynamo work; berth, cradle rest; the rest collapse), factory stand-ins by posture in
  a v2 hive, and a v2 posture override read in the hive's own generator (MB4, MB4b); let_out_gen - v1 air to the berth
  with the cradle full, v2 air to the cradle else set down, v2 plasma to the berth (MB5); looks_written - put_record's
  move clears the old place (MB6 - its target line is gone, the clear lives in `_leftovers`: MB6r) and the re-occupation
  writes her look (MB7); test_hollow_registry gallery_rested - `gallery._rested` itself on 672 women at the show marks
  against its 76526d4 form, failing or fainted never shown (MB9).
* The verifier's "published keys only" note (test_hollow_saves, true by construction): replaced by "every key an old
  record keeps in st is one its row publishes, so the tile shows the record's st whole" (50 records) and a private key
  planted on a real old frame - hidden, read in both places, moved to proc on the first write, the frame's own proc kept.
* `mut_repair.py` (whole `main()` of framework2 and the registry suite per mutation): 13 of 13 CAUGHT - MB1, MB3, MB4,
  MB4b, MB5, MB6r, MB7, MB9, MR1, MR1b, MR2, MR3, MR3b. `mut_v3.py`: MB3, MB4, MB9 CAUGHT. `mut_v2.py` runs only the
  sections that existed at 1f1b076 (not held_update/let_out_gen) and asserts MB6's removed line, so it now stops at MB6
  by design. The builder's `mut_fw2.py` (11) and `mut_r11.py` (5): 16 of 16 CAUGHT (its unpatch turns `_look_slot` into a
  plain function after the G-1 mutations, which prints a TypeError in later runs of that scratch script; the verdicts
  stand).

### Acceptance and regressions (hrun, HEAD 2aecf38)
| command (hrun, from the worktree root) | result |
|---|---|
| `light 120 tests/test_hollow_registry.py` | rc 0, 0 fails, 2 s (now with gallery_rested; still under 3 s: 1.9 s) |
| `light 300 tests/test_hollow_framework2.py` | rc 0, 0 fails, 2 s (the new looks, geometry, held_update, let_out_gen checks) |
| `heavy 2400 tests/test_hollow_saves.py` | rc 0, 0 fails, 12 s (17 checks) |
| `heavy 2400 tests/test_hollow.py` | rc 0, 0 fails, 139 s |
| `heavy 2400 tests/test_hollow_safety.py` | rc 0, 0 fails, 64 s |
| `heavy 2400 tests/test_hollow_body_devices.py` | rc 0, 0 fails, 27 s |
| `heavy 2400 tests/test_hollow_work_devices.py` | rc 0, 0 fails, 22 s |
| `heavy 2400 tests/test_hollow_holds.py` | rc 0, 0 fails, 47 s |
| `heavy 2400 tests/test_hollow_creative.py` | rc 0, 0 fails, 120 s |
| `heavy 2400 tests/test_hollow_aliens.py` | ALIENS_RESULT |
| `light 300 tests/test_hollow_captive_mind.py --no-world` | rc 0, 0 fails |
| `light 300 tests/test_hollow_devices.py` (Node) | rc 0, 0 fails |
| light extras: safety --unit, work_devices --unit, panel --unit, economy, lines, words, hive_v1_pin, people --no-browser, panel_math | all rc 0, 0 fails |
| `p5_day.py` (the verifier's: one game day of the v1 beat out of the world, base 76526d4 vs head, 4 doctrines) | identical end state for harvest, labor, archive, choir (~244 KB JSON each); no error reported |
| `p1_ghost_look.py`, `p6_inworld_look.py` (head) | GHOSTS []; a held woman with no look has one after her first touch |
| `mut_repair.py` / `mut_v3.py` / builder's `mut_fw2.py` + `mut_r11.py` | 13/13, 3/3, 16/16 CAUGHT |
| owncheck `--base 76526d4 --head fp/wp13 --allow runs/wp13/allow.txt` | CLEAN (60 files); worktree clean, no .pyc; 4 new commits signed with both attribution lines |

The merged tree (scratch worktree: factory 683a3f2 + fp/wp13 2aecf38, `git merge --no-commit --no-ff`, clean; fp/wp13 also
merges cleanly into the newer tip 4ea8086): registry, framework2 (its background-cursor check active and green), background
(WP-17), cantor2, economy, logistics (WP-15) - all rc 0 light; saves (74 s), test_hollow (381 s), safety (260 s) - rc 0, 0
fails (slow under a shared machine). `p1_ghost_look.py` on it: `background.work_one` leaves no look (GHOSTS []).

### Notes for the coordinator (repair round)
* Hand-off for WP-30/WP-14 (manager.py): write `sm["hl"]` at taking and prefill AND for the held women of an old save
  (at load, from their records, once) - today an old save's woman held out of the world shows a null look on the tile
  until she is moved or comes into the world (where her first touch now writes it).
* Observation, not changed (kindspec.py is WP-03 -> WP-28's): the registry's rule DSL reads a non-finite or non-numeric
  med value (NaN, inf, True, a string, a list) as missing, so `rested()` treats it as fit; v1's gallery._rested failed
  closed on most of them (float() raised or compared False). Only corrupt data reaches it; the gallery check covers the
  valid domain (numbers, 0, None, False) like the registry's other parity checks.
* Unchanged from the build: the chunk hand-off (`runs/wp13/handoff_chunk_hdev_tile.patch`) is still needed before any
  browser sees lk/g; fp/wp13 merges cleanly into the factory tip 4ea8086 (`git merge-tree`).
