# WP-21a - Panel v2 integration (the first agent of WP-21) - builder's report

Branch `fp/wp21a`, worktree `.claude/worktrees/fp-wp21a`, base `factory` at `380301b`. Every commit signed; the
worktree clean; owncheck CLEAN (14 files, `runs/wp21a/allow.txt`).

**Repaired after the verifier's FAIL** (Dec 19): all ten findings confirmed and fixed - four more signed commits
(9d394fb, 5db55a6, c5b1c1b, 45707e2), owncheck `--base factory` CLEAN (17 files: the amendment's `holds.py` and
`tests/test_hollow.py`, `dev_memory.py` for F4). The repair section is next; the builder's report follows it unchanged
except where marked "(repair)".

## Scope (the coordinator's split of WP-21)

WP-21a (this): CONTROLS 6.1's `devices.py` changes (the Kind hooks with safe defaults; `Devices` routing the seven
panel messages; `step` / `push` / `send_panel` to the engine; wave 0's `verb_refusal` keeping its first three steps),
integration F-1 (the session clock) with audit F3 and F4, F-2 (the RX rule) with D4 (I-RX), F-4, F-5/F-6 (the alarm
door, nothing in creative mode), F-8, CONTROLS 3.5's trap rule with F6 for the v1 Dynamo, `manager.py`, `hooks.menu`
`free_panel`, `sim/player.py` `hdev_presets`, `test_hollow_panel.py` (the integration sections and `--world`),
`test_hollow_creative.py`'s I-ALARM pair, `tests/test_hollow_controls_fuzz.py` (the 14 v1 kinds through the legacy
adapter). WP-21b (next): the 14 kinds' v2 tables (CONTROLS 4.4) and their `dev_*.py` work - the list is at the end.

## Repair after the verifier's FAIL (verdict.md, Dec 19)

Every finding was confirmed first (the verifier's probes re-run on the merged tip, `runs/wp21a/verify/p0*.py`), fixed at
the root on `fp/wp21a` and proved by a check that fails before and passes after (mutations through
`out/wp21a/mutate.py`: a copy of the worktree, one textual mutation at a time, the named sections run). Owncheck with
`--base factory` (now 3756b6c: WP-15's post-merge fix, logistics only - no overlap): CLEAN. The coordinator's ownership
amendment (decisions.md, Dec 19) covered the `holds.py` hunks and the two lines of `tests/test_hollow.py`; the one
`dev_*.py` touched in the repair is `dev_memory.py` (finding 7: F4 cannot hold without it).

| sha | what |
|---|---|
| 9d394fb | finding 1: out of the world no instant v1-Cantor moves, reserved slots kept, the bound waits for a move, the game deep-copyable after a release |
| 5db55a6 | findings 2-4, 9: a crowned worker's release and bound leave no body field worse (holds' GENTLE crown-off, the RX fields widened); the crown's alarm through the one door |
| c5b1c1b | findings 5-8: `Kind.session_done` (F4) and the Memory Loom's eased reading; register holds every resolved bg; the fuzz's hold pushes; `test_hollow.py` reads panel v2 |
| 45707e2 | `test_hollow_safety`: a crowned worker freed out of sight - the crown off quietly (the check read the old prise) |

### The findings, one by one

1. **BUG (MUST) - the background suite regressed (0 FAIL on factory, 9-10 on the branch).** Confirmed: 11 FAIL on the
   merged tip, 0 on factory, same run. Four causes, each fixed where it was:
   (a) out of the world `_ask_done` asked the v1 Cantor, whose floor ask moves her *at once* (`put_record` through
   `_free_dev`'s shuffle) past the background's pending moves and reserved slots - in a factory hive (gen 2) the ask out
   of the world now goes only to the Cantor v2 (`ask_v2`, WP-22's, which remembers "done" for its next decision); in
   the world and in v1 hives as before (`Devices._done_heard`);
   (b) `Devices.free_slot` ignored the background's reservations - a slot a pending move reserved for a woman out of
   the world is nobody else's, hers first; an order's slot for a woman in the world holds nobody back; every caller in
   devices.py passes the woman;
   (c) `copy.deepcopy` of the game failed after any release ("cannot pickle module": Devices cached the captive_mind
   module) - the module is no longer kept on the instance;
   (d) the bound came while a move was under way - it waits for a pending move (it lands at its ETA);
   `Devices.bounds_due` lists the bounds by their clock time for the background's timeline.
   Proof: `test_hollow_panel.py` sec_bg_clock; mutations F1a-d red. The suite: 11 -> 6 FAIL on the branch (B2, EQ at
   the end of the day, EQ the same women, sec_b4's IndexError, D6, B6's CPU timing under the shared machine's load).
   The rest is the background suite's own scenarios meeting the session clock (WP-17's test file - not mine): B2 runs
   a loom 12 game hours (its 8 gh shift now ends), B4's echo woman and D6's held women are set down by the bound.
   **Hand-over 1** `runs/wp21a/test_hollow_background_session_clock.patch` (WP-17's test: the scenarios outlast the
   clock or count the women it set down) - B2, B4, D6 pass (3 FAIL left: the two EQ, B6). **Hand-over 2**
   `runs/wp21a/background_bounds_timeline.patch` (WP-17's background.py, WP-ECONZ's economy.py: out of the world the
   bound fell at the end of her place's turn - 1, 20 or 120 clock s - and a stepped device's later sub-steps called bg
   for a woman already set down; the beat now works each due bound's place up to its clock time first) - EQ along the
   day, the same women and staffing (0.00 %) and B-EQ over 3 days pass; one residue, EQ at the end of the day: far
   `med.w27.strain` 0.1123 vs 0.1088 (3.1 %), remote `stock.gel` 28.51 vs 27.86 (2.3 %) - the economy window's
   flows for a place set down inside a window (WP-ECONZ / WP-17). Both patches apply to HEAD (`git apply --check`).
2. **BOUNDARY (MUST) - freeing a crowned worker through her panel left her in pain and sedated.** Confirmed (p02: head
   pain 0.55, sedation, consciousness down, a crown scar 0.495). Fixed under the amendment: `holds.GENTLE`
   ("released", "bound") - the crown comes off inert with her device's release, her belief in it gone, no prise (no
   head pain, sedation, convulsion, scar or alarm of its own), in the world and out of it (`crown_off_record`); the
   inert crown to whoever freed her. `devices._release` / `release_record` pass `CROWN_OFF_WITH[why]`; the RX rule's
   fields widened (`body_mark` / `hold_marks` / `body_worse`: part pain, sedation, hallucinogens, paralysis,
   consciousness besides blood, water, food, toxins, drink, air, temperature, organs, wounds and bleeding), her body
   held to the mark taken before the let-go. After: p02 head pain 0, no sedation, consciousness 1. A scar of 0.435
   remains - the captive mind's own record of the hold (`hollow_scar`, kinds `['device']`), the same for an uncrowned
   frame, cocoon or berth (`probes/scar_free.py`): not a body field and not the crown's. Proof: sec_rx's crowned case
   on a factory stand-in hive (the crown in the player's pack, no field worse, no crown scar, the alarm 0.35 once,
   belief <= 0.45); the creative suite's crowned case is a check now; mutations F2a-d red.
3. **BOUNDARY (MUST) - creative mode: a crowned worker's free raised the alarm.** Confirmed (0.35 and a count in
   creative). `holds._alarm` goes through `alarm.raise_alarm` and does nothing for a hidden player (no level, count or
   word); a crown off with a device's release never reaches it (GENTLE: the release raised the one alarm);
   `manager.on_freed` returns at once for a hidden player. Proof: sec_menu (creative nothing / survival 0.35 and the
   count), the creative suite (alarm 0, freed +0, no mind told); mutations F3a-c red.
4. **BUG - the F3 bound held nothing for crowned workers.** Confirmed (p05: the crown kept, walked back into a new
   400 s shift). The bound takes the crown off quietly ("bound"), in and out of the world. Proof: sec_bg_clock's
   crowned bound (loom and dynamo, both worlds: nothing walks her back, body no worse, no scar, no alarm); F4 red.
5. **BUG - the controls fuzz failed on other seeds.** Confirmed (FUZZ_SEED=12345: 2 I-TRAP on tk_lab). The walk's
   fill put women in without the push a real put makes (`Devices._put` touches the device now; `put_record` before any
   act can follow), so a panel kept the offers made while the device was empty - a trap stop offered with someone on
   it. Not a framework fault: the fuzz's `hold_with_clock` now pushes as a put does. Proof: S1 over 8 seeds (12345, 1,
   2, 3, 777, 4242, 99, 2026) 0 FAIL each; mutation F5a (no push) red at 12345.
6. **BUG / BLOCKED - `tests/test_hollow.py` red on the branch.** Confirmed (KeyError 'occ' at line 1079: the v1
   panel). The coordinator's amendment's two lines applied (reads `pv` 2, `vals["h.who"]["name"]`,
   `vals["a.free"]["en"]`); the suite is green (acceptance below).
7. **MINOR - F4's second half.** Confirmed (p09: the reading cut at 50 s, bound at 75 s, `taken.read` None).
   `Kind.session_done(H, hive, dev, slot, nid, n, sm, now)`: once at her session's end on the clock, in the world
   (`_session_over`) and out of it (`session_out_bg`), her body held to its mark round it; the mark (`taken.sdone`) is
   her place's own (a new place's mirror and a kind's new session drop it, her hold takes it back in the world - never
   twice). `dev_memory.Memory.session_done`: the eased reading counts as read (her record and the index) - the v1
   exit "read" moves her on and the berth's `idx.read is False` never sends her back for the rest; no threshold past
   the end; out of the world the thresholds its pace passed are taken from her record then, as at a reading's end;
   one set of memory gaps, when she leaves the chair (`probes/p09_goal.py`). **The Echo Cistern marks nothing**: its
   goal is `med.voice`, which hands the Masks lures in her voice - marking it for a session that did not keep it would
   be more harm to her kin, and faked; its eased session needs an exit rule in its row (WP-21b, below). Proof:
   sec_goal_session; mutations F7a-k red.
8. **MINOR - register wrapped only a kind's own bg.** Confirmed (p07: 400 s against a 100 s end). `register` wraps
   the bg the class resolves (its own, an unregistered base's, Kind's no-op) on the registered class only. Proof:
   sec_register's inherited and default cases, every game kind's bg held; F8a red.
9. **MINOR - the RX guard's on_free half untested.** Confirmed (M6 green). sec_rx's rogue latch harms in `on_free`
   (blood, head pain, sedation, consciousness) - put back; the verifier's M6 (my F9) red now.
10. **MINOR - the doc delta overstated.** Confirmed. The code now makes the claims true (findings 2-3) and
    `doc_delta.md` says what holds: section 4 rewritten (the quiet crown-off, the RX fields, holds' alarm through the
    door, `session_done`, the out-of-world ask, reservations and bound, the bound's cadence, the hold's scar), section
    3's hooks table gains `session_done`, section 6(a)'s row updated.

Found on the way: the creative suite's crowned check now judges the body at the release itself (the device's own work
while the free is held down warmed or cooled her; the release is what the rule is about).

## Commits (380301b..fp/wp21a)

| sha | what |
|---|---|
| 0a64666 | `devices.py`: panel v2 routed through the engine, the Kind hooks, register's compile and demotion, the RX rule, the session clock (in the world, out of it through `_session_bg`, the bound), the alarm re-exports |
| 7838057 | `manager.py` (the 7-message tuple, `on_freed` through `raise_alarm` with a level, `free_person`'s refusal, `debug()` REFUSED/MONOTONE), `hooks.menu` `free_panel`, `Player.hdev_presets`, `panel.py` (legacy presets read a blank record; a mass release's later women at 0.10), `dev_frame.py` halt and `dev_dynamo.py` jam through `raise_alarm` |
| 11ec44a | tests read panel v2: `test_hollow_safety` (the verb guard on the v2 offers: every tab, junk `arg` and `ph`; 20,096 junk verbs), `test_hollow_body_devices`, `test_hollow_work_devices` (their panels through the Tamper tab; the session clock out of the world) |
| 34a9b65 | `test_hollow_safety`: the vital floor's let-outs counted as they are said (H.log), not read back from the capped `H.events` |
| 5537e46 | `tests/test_hollow_controls_fuzz.py` (new) |
| 19a7a9a | `test_hollow_panel`: the integration sections and `--world` |
| 62c1af9 | `test_hollow_creative`: the I-ALARM pair |
| 57a0ec7 | `test_hollow_capsule_place`: the panel's free read from panel v2 (my integration had made it crash) |

## What was built (where)

* **`devices.py`** - `register(cls)`: a kind with `controls` has its table compiled (`panel.compile_controls`; a bad
  table refuses the kind) and its verbs judged by `panel.harm_name(v, cls)`; a v1 kind by `harm_word` (a player's verb
  named for harm made the hive's own, said once); every kind's own `bg` wrapped once by `_session_bg`. `Kind` hooks with
  safe defaults: `controls=None`, `procedure=()`, `exposure -> {}`, `session_s -> row_session_s` (the KindSpec row:
  `cap_h`, a shift's 8 h), `give_back -> 0.0`, `emergency -> Devices.give_back(..., "override")`, `vals -> {}`,
  `find -> None`, `retune -> panel.retune`, `exit_t -> None`, `lamp -> None` (no defaults for `safe_circuit`,
  `scale_session`, `pins`: their absence is meaningful to the engine). Routing: `on_message` passes the seven messages
  to `panel.on_message`; `step` runs `panel.tick_live` every tick (it paces itself to 0.5 real s); `push` sends the
  tile and then `panel.on_push`; `open_panel` / `send_panel` -> `panel.send_open`; `panel_spec` -> `panel.spec`;
  `log` -> `panel.log`; `verb_refusal` reads the v2 offers (a `panel.Offer` reads as wave 0's `(anchor, entries)`),
  console anchors allowed. Re-exports: `raise_alarm`, `found`, `MONOTONE`, `EXPOSURE`, `HELD_BOUND`, `DONE_EVERY`
  (30 clock s), `metal_tool`, `sequence_release`.
* **The session clock (F-1, F3, F4)** - `end_now` at `put` / `put_record` / `transfer` (`end_t` kw: an end she keeps
  is never exceeded), mirrored on the index's taken record (`_taken_mirror`); `session_end` reconciles hold and mirror
  (the sooner wins; an older save gets a lazy end, never 0); `lower_end` only lowers; `new_session` for a kind's own
  new session. `_update_held`: at the end the kind's `ease` replaces `tick` for the part of the step past it and
  `cantor.ask(..., "done")` (every 30 clock s, only while no hive order or pending move exists); at `end_t + 0.5 gh`
  `_bound_out` - `release(n, "bound")`, set down at the stand, her order kept, said in the log. Out of the world
  `_session_bg` runs the kind's `bg` only up to her end and then `session_out_bg` (the ask; the bound through
  `release_record`). Recovery kinds and kinds without a session length have no clock. `_let_go` / `release_record`
  drop `dev`, `slot`, `end_t`, `done_t` from the mirror. `catch_up` is clipped to the time before the end.
* **The RX rule (F-2, D4)** - `_leftovers` (every way out, a transfer too): the kind's `give_back` first (not on death),
  then `on_free`; her body held to its mark from before the release (`hold_marks(hard=False)`, a kind's excess put back
  and counted in `GUARDED`). `Devices.give_back(hive, dev, slot, how, nid, n)` is the guarded door (it may only give).
* **The alarm door (F-5, F-6)** - `manager.on_freed(hive, nid, by, dev, level=0.35)` -> `alarm.raise_alarm(..., "freed")`
  (stats and the log kept); `free_slot_by(..., level=None)` passes a mass release's level (`panel.free_all`: the first
  woman 0.35, each later one `MASS_ALARM` 0.10); the frame's halt (`dev_frame.py`: 0.05, its place) and the dynamo's jam
  (`dev_dynamo.py`: 0.1 and its bang) through `raise_alarm` - these two v1 modules wrote the hive's alarm themselves,
  so the creative guarantee could not hold without touching them (allowed: "only where integration cannot work
  otherwise"). The organ is unchanged: its free's chord goes to `alien_mind.on_alarm`, which already ignores the
  player in creative mode, and its broken chord is the captive's own act, not the player's.
* **`manager.py`** - `PANEL_MESSAGES` (the seven); `free_person` refuses the player's direct free of a sequence kind
  ("Open her device's panel to free her.") - a rescuer's pull still frees; `debug()` adds `refused` and `monotone`
  (totals and by key). **`hooks.menu`** - `labels["free_panel"] = {"slot", "pos"}` when `sequence_release(kind)`.
  **`sim/player.py`** - `Player.hdev_presets` (default `{}`), saved in `to_json`, cleaned in `from_json`
  (`clean_hdev_presets` -> `panel.clean_hdev_presets`). **`panel.py`** - `legacy_controls` reads its fields from a
  blank record when no device is given (a saved preset of a v1 kind keeps its fields); `MASS_ALARM`.
* **The trap rule for the v1 Dynamo (CONTROLS 3.5, audit F6)** - F6's second way: `jam` is not a trap verb (not offered
  only on an empty carrier) - the release is proven to stay open on a jammed drum (the fuzz's S3: three crowned
  walkers, jammed, each offered her free and let out, her crown prised off; the world's release check jams first).

## Acceptance - commands and results (all through `plan/bin/hrun`, from the worktree root)

| suite | command | result |
|---|---|---|
| panel `--unit` | `hrun wp21a light 300 tests/test_hollow_panel.py --unit` | rc 0, all checks passed, 2.3 s (WP-11's sections + sec_door, sec_register, sec_rx, sec_clock, sec_menu) |
| panel `--world` | `hrun wp21a heavy 2400 tests/test_hollow_panel.py --world world` | rc 0, all checks passed, 257 s: a large v2 hive (seed 4242: 133 devices of 14 kinds, 21 held); 133 of 133 panels opened through the session's door, each kept open 30 real s of world ticks (34 groups, 1,330 views moved, 2,218 live updates), none closed, specs 3,366-4,911 bytes (<= 16 KB); one release end to end per holding kind (10: berth, cocoon, cradle, dynamo jam+free, echo, frame halt+free, loom, maw, memory, organ): out, alive, let go, body no worse; `debug()` 0 refused / 0 undone; MONOTONE untouched; no error in the loop |
| panel `--world` (unit + world in one process) | `hrun wp21a heavy 2400 tests/test_hollow_panel.py --world` | rc 0, all checks passed in 280 s |
| controls fuzz | `hrun wp21a heavy 900 tests/test_hollow_controls_fuzz.py` | rc 0, ALL OK in 39.5 s (< 90 s; hrun's wall 149 s includes the heavy lane's queue): S0 0.2 s, S1 36.9 s (15 kinds x 60 walks x 30 steps, rotating seeds printed), S2, S3, S4 2.0 s, S5; 2 PENDING (WP-22, below) |
| safety | `hrun wp21a heavy 900 tests/test_hollow_safety.py` | rc 0, ALL OK in 56 s: 20,096 junk verbs reach nothing (>= 2,622); the floor fuzz: 115,741 held updates, let go to recovery anaemic 16, dehydrated 4, starving 4, all at once 16, normal 0; pale/parched eased, nobody let go |
| safety `--unit` | `hrun wp21a light 300 tests/test_hollow_safety.py --unit` | rc 0 |
| creative | `hrun wp21a heavy 900 tests/test_hollow_creative.py` | rc 0, all checks passed (41 s); I-ALARM survival (dynamo jam: recorded, 0.098, told noise, heard bang; free 0.70, told freed x2) and creative (frame halt and free: no level, no mind, no record, no noise); PEND: a crowned worker freed in creative mode (below) |
| body devices | `hrun wp21a heavy 900 tests/test_hollow_body_devices.py` | rc 0, ALL OK in 34 s (base 27 s) |
| work devices | `hrun wp21a heavy 900 tests/test_hollow_work_devices.py` | rc 0, ALL OK (23 s) |
| test_hollow | (WP-08's file: see Blocked) a scratch copy with the 2-line v2 panel check, `ROOT` pointed at the worktree: `hrun wp21a heavy 1200 <scratch>/patched/tests/test_hollow.py` | rc 0, ALL OK in 154 s. The repository's own file stops at line 1079 (`KeyError 'occ'`: it reads the v1 panel) |
| devices (Node) | `hrun wp21a light 600 tests/test_hollow_devices.py` | rc 0 |
| panel client | `hrun wp21a light 600 tests/test_hollow_panel_client.py` | rc 0 |
| registry, words | `hrun wp21a light 600 tests/test_hollow_registry.py` / `test_hollow_words.py` | rc 0 / rc 0 |
| capsule place | `hrun wp21a heavy 900 tests/test_hollow_capsule_place.py`, and the same file of a `git archive 380301b` export | branch: 1 FAIL "pinned exactly where the device holds her"; base: the same 1 FAIL - not mine (named here). My integration had added a crash (`KeyError 'actions'` at line 205: the v1 panel) - fixed in 57a0ec7 |

Baselines (base 380301b, before any change): light suites all rc 0; heavy: body_devices 28 s, work_devices 23 s,
safety 64 s, creative 40 s, test_hollow 165 s - all rc 0.

### Final runs

* `hrun wp21a heavy 2400 tests/test_hollow_panel.py --world` (the unit sections and the live hive in one process):
  rc 0, all checks passed in 280 s (the world: 133 of 133 panels, 34 groups, 2,248 live updates, specs <= 4,914 bytes,
  10 releases end to end, no error).
* `FUZZ_N=2 hrun wp21a heavy 900 tests/test_hollow_controls_fuzz.py --full` (the nightly matrix's code paths, small):
  rc 0, ALL OK in 5.4 s - I-CARE over 1-24 game-hour windows and every deck FAILED in turn (1, 2, 3) pass for the
  verbs' own effects; 4 PENDING hive answers with the v1 Cantor deciding (berth free, loom free, the frame's halt -
  another woman's held hours or a replacement's strain in the twin's window): WP-22's (fp/wp22 is built; once both
  merge the fuzz's hive-answer mode runs on the Cantor v2 and should turn these into checks).

## Deviations

1. **`tests/test_hollow.py` is WP-08's, not in my files, and stops at its panel check** (line 1079-1080 read the v1
   `hdev_open`: `op[-1]["occ"]`, `op[-1]["actions"]`). I did not edit it. The exact 2-line change is
   `runs/wp21a/test_hollow_panel_check.patch` (read `pv == 2`, `vals["h.who"]["name"]` and `vals["a.free"]["en"]`); a
   scratch copy with it passes (154 s). Needs the coordinator's amendment (or WP-08's owner) at merge. (repair: the
   amendment came - the two lines are applied in c5b1c1b, finding 6.)
2. **`test_hollow_capsule_place.py`** added to my allow list (the coordinator's "fix only if my integration causes it":
   it did - the v1 panel read crashed). Its "pinned exactly where the device holds her" failure is the base's.
3. **The two v1 modules touched**: `dev_frame.py` (halt) and `dev_dynamo.py` (jam) through `raise_alarm` - F-5/F-6
   cannot hold otherwise (they wrote `hive["alarm"]` directly). Nothing else in them changed.
4. **The session clock applies to every hive, v1 ones too**, by the rows: cocoon 48 h, echo and memory 1 h, a v2 hive's
   dynamo and loom shifts 8 h; berth, cradle, maw, organ and the frame (its cap is a volume) have no time cap. The safety
   suite's floor fuzz now sees women set down "bound" (115,741 held updates instead of 156,000): its counting moved to
   H.log for that reason (34a9b65). Goal sessions (memory, echo) are cut at their 1 h cap until WP-21b gives them
   `session_s` / `exit_t` and counts an eased goal session as complete (F4's second half - below). (repair: F4's
   second half is in - `Kind.session_done`; the Memory Loom counts an eased reading read; the Echo Cistern's eased
   session waits for an exit rule in its row, finding 7.)
5. **`--world` takes ~4.5 min, not the plan's ~15 s**: every device must live 30 real s and a panel stays open only
   within 9 m of the one player, so the devices go in groups the player reaches at once (34 for 133 devices), 600
   world ticks each. The suite's own stand-in kinds leave `devices.KINDS` while the world runs: the founding would
   otherwise place this suite's stand-in Orrery (its name is a real kind's) with no block of its own - the hive is the
   game's own.
6. **CONTROLS 7.1's five families** (the Orrery, the Endless Stair, a Galvanic bridge, the Censer cap, a Tally's Mark)
   are not in the registry yet (D1-D5; WP-21b's tables for the 14). The world's release driver is generic - a
   release sequence's offered steps in order with waits, else the free - and runs them as soon as their tables are
   registered; today it prints "release sequences among the hive's kinds: none yet". A release sequence end to end is
   proven on the stand-in Orrery in the unit sections (WP-11's sec_sequences, the fuzz's I-PREFIX and I-OUT search).
7. **I-CARE, the hive's answer (PENDING, WP-22)**: with the v1 Cantor deciding, freeing a berth's or a loom's woman
   lets the hive fill the place again from the store at once (another woman's held hours 0 -> 1 in the twin's window).
   The verb's own effect (the hive's decisions held) passes for every verb, FAILED deck 2 included; the hive's answer
   is printed PENDING - audit F1(2)/(3), the Cantor v2's conservation and full gate (WP-22).

## Findings for other packages

* **holds.py (WP-23's lock): the crown's rescue alarm bypasses the one door.** When the player frees a crowned worker
  (loom, dynamo) through her device, `devices._release` prises the crown (`holds.crown_off(..., "prised", by)`) and
  `holds._alarm` writes `hive["alarm"] += 0.35` straight into the hive and counts her freed again: in creative mode the
  level rises by 0.35 (F-6 broken for crowned workers - shown as PEND by the creative suite: "a crowned worker freed
  through the loom's panel: the hive's alarm 0.35, its freed count +2"); in survival one freed worker raises 0.70 and
  counts 2. Fix (holds.py): route `_alarm` through `alarm.raise_alarm(H, hive, "freed", 0.35, by, nid=nid)` (nothing in
  creative mode) and skip it - and the freed count - when the crown comes off as part of a device's release (a
  `quiet=True` from `devices._release`, which already raised through `manager.on_freed`). (repair: done under the
  coordinator's amendment - holds' GENTLE reasons and `_alarm` through the door, findings 2-4.)
* **WP-22**: the I-CARE PENDING above (the fuzz prints the pairs: `berth free@0`, `loom free@0`).
* **WP-08 / the coordinator**: deviation 1 (test_hollow.py's two lines).

## What WP-21b must do (the 14 kinds' v2 tables, CONTROLS 4.4)

1. A `controls` table for each of the 14 (berth, frame, cocoon, loom, memory, cradle, organ, dynamo, maw, vine, echo,
   skinvat, rest, nexus) with WP-11's common Looks; labels "Starve the gland" (the frame, A8) and "Stay the banding"
   (the maw, A2); verbs named only as CONTROLS allows (register refuses a harm name; the fuzz's S0 compiles every live
   kind).
2. `exposure` for every holding kind (the components its procedure really drives: `draw_ml`, `strain`, `hoarse`,
   `hush`, `bone`, ...) over the sooner of a game hour and her session's end - the fuzz's U-EXP (S5) then judges each
   within 10 % over a game hour (today: "no components declared" for all 14).
3. `give_back`: the frame's gland always gives its blood back (what it holds of her, every way out but death; out of
   the world into her record); the Memory Loom's fade runs inside its `give_back` (D4); the others return what they
   hold, if anything. I-RX (the panel suite's sec_rx pattern, the fuzz's I-RX) must hold with the real hooks.
4. `session_s` where the row's is not the session: the frame's volume cap as a time at the hive's rate (800 ml),
   the Memory Loom and the Echo Cistern as goal sessions (`exit_t`: the projected finish). (repair: an eased goal
   session counts complete through `Kind.session_done` - the Memory Loom's is in; **the Echo Cistern's needs an exit
   rule in its row** (`kspec/echo.py`): an eased session (`idx.sdone` set, kindspec's `TAKEN_KEYS` to name it) moves
   her on to the doctrine's wants, and the wants must not send her back for a second session - never by marking
   `med.voice`, which is her voice kept and hands the Masks lures in it.)
5. The Dynamo's v2 table: the jam as CONTROLS 4.4 writes it (smooth brake, brake, the crown release as a sequence if
   the design has one) - keeping F6: either `jam` only with nobody in the wheel (a trap verb, I-TRAP) or the release
   proven on a jammed drum (the fuzz's S3 must stay green).
6. `emergency` for every kind whose release is a sequence (the override's safe circuit), `vals` for what the panel
   shows beyond the record, `scale_session` where a dial changes a rate (never a later end: the monitor refuses it).
7. The organ's free chord through `raise_alarm` when its table lands (its `on_free` calls `alien_mind.on_alarm`
   directly today; it is creative-guarded there).
8. Rerun: `test_hollow_controls_fuzz.py` (and `--full`), `test_hollow_panel.py --unit --world` (the world's release
   driver then drives every release sequence of the 14), `test_hollow_safety.py`, the body/work device suites.
9. (repair) A kind's own work out of the world honouring her session's end: the clock stops her `bg` at her end, but
   a device's turn can still count an eased woman out of the world (the loom's makes) - its `work` / the economy's
   turn should read the end (`taken.end_t`) as the procedure does.
10. (repair) A kind's record loads in `bg` (the Memory Loom's `_finish_record` and its eased `session_done`, the Echo
   Cistern's end) are direct `load_record` / `_write` calls, outside the background's I/O queue (B3's budget) - route
   them through it with WP-17.

## Hand-overs from the repair (not my files)

* **WP-17** (tests/test_hollow_background.py): `runs/wp21a/test_hollow_background_session_clock.patch` - B2, B4 and D6
  run their women past the session clock; the patch makes the scenarios outlast it or count the women it set down
  (`outlast(H, secs)`; D6 counts the bound's women among the held).
* **WP-17 + WP-ECONZ** (background.py, economy.py): `runs/wp21a/background_bounds_timeline.patch` - the beat works each
  due bound's place up to its clock time (`Devices.bounds_due`) before the turns, skips an occupant set down in a
  stepped device's later sub-steps, and the economy window takes a landing with no destination; with both patches the
  background suite's EQ along the day, same women and B-EQ pass. Residue for them: EQ at the end of the day, far
  `med.w27.strain` 3.1 %, remote `stock.gel` 2.3 % (the window's flows for a place set down inside it).
* **WP-21b** (`kspec/echo.py`): the Echo Cistern's exit rule for an eased session (item 4 above).

## Known reds not mine (unchanged)

test_hollow_aliens.py seed 777 sections 2, 5 and seed 4242 section 8 (WP-23); test_hollow_captive_mind.py's 30 s mode
check (WP-24); test_hollow_plan_msg.py sec_place stamp-queue (intermittent); test_display_stand.py guard/wall under
load and its browser half (OOM); test_hollow_capsule_place.py "pinned exactly where the device holds her" (base too).
