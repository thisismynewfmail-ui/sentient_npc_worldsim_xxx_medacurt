# WP-14 Generator v2 completion - post-merge re-verification

**Verdict: FAIL** (1 boundary, 3 minor). All five findings of the first verdict are fixed at the root. But attacking audit
C1 turned up one boundary gap the repair left open: minors who are not the player's followers. The coordinator's
intermittent `sec_place` check turns out to be a defect in the test, not in the Stamper, and the evidence for that is
below. After the travel hand-off was merged, neither fast-travel guard is proved by any test.

**What was verified.** The trunk `factory` at 380301b. WP-14 was merged at ad2652b, and its files there are byte-identical
to fp/wp14 4ac9485. Since the merge only `sentient/sim/npcs.py` has changed, through main's F6 "take_everything" op, which
is not WP-14's.

**Where things are.**
- Worktree: a fresh detached worktree, `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp14`, removed
  at the end.
- Runs: every one went through `plan/bin/hrun` as `wp14-rv`, one heavy run at a time.
- Logs: `runs/wp14-rv/logs/` (`<HHMMSS>_<pid>_<name>.log`).
- Probes, scratch trees, chains and notes: `out/wp14-rv/` (probe/, mutE/, mutF/, chains/, notes.md).

## 1. The first verdict's findings, one by one

| # | finding | status on the trunk | evidence (re-run here) |
|---|---|---|---|
| 1 | boundary C1(c): fast travel set a follower under 18 down in the gate's recess | **fixed at the root** | 4ac9485 `_place_companions` sends a companion under 18 whose spot is in a hive or its pad through `teleport_near` (to the gate spot), and moves the out-of-world member's `sm["pos"]` to the gate. The `npcs._minors_out` backstop runs every tick. The first verifier's `probe_travel_minor.py` (064227_9705): she arrives at the gate spot [1001.5, 57.02, 304.5], 0.0 m from it, not in the hive or its pad, and is never inside in 400 ticks. The repairer's `probe_travel_patch.py` (064321_10096): before any tick she is already at the gate spot. My S3 (063222_7179): followers of 15, 16, 17.99 and 17.999 plus one of 30, and a party member of 15 out of the world. None of them is seen by the Hollow's step or by the browsers in the hive or its pad, and none is inside in 200 ticks. The out-of-world member turns up at [1001.5, 57.02, 304.5], clear. Caveat: finding C below |
| 2 | boundary C1(a): a curious girl or a guard of 17 walked into a hive after a noise | **fixed** | `Action.go` and the long-trip waypoint now ask `ctx.minor_refused`. The first verifier's `probe_minor_noise.py --open` (064254_9895), with the gate broken: the girl of 15 and the guard of 17 never investigate and are inside on 0 ticks. The suite's `sec_minor_noise` is green in 9 runs |
| 3 | minor: audit 2 #10, the map marker keeps a deck's y | **fixed** by 4ac9485 (reviewed in full: `set_marker` keeps a finite y below the land inside a gen-2 hive at deck >= 1; `_wild_target` ends a journey on the land) | `probe_travel_patch.py`: y 29 is kept (deck 2); far off, above the land, or with no y, the land's height is used; the journey aims at the land. No suite checks it: finding C |
| 4 | minor: three guards proved by no test | **fixed** | The `teleport_near` redirect, `_tell`'s pull-back and the Follow action under the hold are all checked and green on every run. But see finding C: the fast-travel proof did not survive the merge |
| 5 | minor: growth's block path could lose writes | **fixed in the code** | Read in full (8226e14). `_stamp_first` stamps a loaded chunk that is still waiting before the tracked write. `_write_block` returns 1/0/-1. `_on_chunk` returns early for a chunk that is gone and keeps an entry until it is written or already held. Writes outside the world's height are skipped. `World.set` only fails for y or an unloaded chunk, so -1 means exactly "not loaded". The stamp's consistency is proved in finding B (A). The new test check it added is flaky: finding B |

The mechanical gates hold:
- The 17 commits in 76526d4..fp/wp14 are all signed and all end with both attribution lines.
- No `.pyc` in the diff or the worktree.
- The repair commits stay inside `allow.txt`. The only file outside it is `sentient/sim/travel.py`, in 4ac9485, which the
  coordinator applied. It is identical to `runs/wp14/handoff_travel.patch`.
- No string a player sees was added by the repair or the hand-off, and the word scan of their diff is clean.

The repair's tests were not weakened:
- The town-watch checks were tightened: `goal_in` was added.
- dc27a8c's band check either reads the founding's seeded records directly (3 of 5 runs here) or two records written from
  the world after a release (2 of 5). In both cases the band is checked and the glyph is checked absent.

## 2. Findings

### A. BOUNDARY (audit C1, decisions: "adults only, everywhere a hive touches ... minors' rules in routing and activation too"; boundary 3): a minor who is not the player's follower is left standing in a hive, and the NPC manager's activation brings a minor into the world inside one

**The gap.** Only the party is covered.
- `npcs._minors_out` (npcs.py:5250-5277) moves only `p.party` members with `d["party"]`.
- `NPCManager.activate` (npcs.py:786) has no minors' rule at all. WP-02's `_minor_inside` covers only the Hollow's own
  activation of its units and captives (`manager.activation_order` / `activate`, :1663/:1693).
- Nothing else moves anyone under 18 out of a hive.
- The repair's docstrings name "a hive founded round one, an old save", but only for followers.

**Ways a non-party minor ends up inside:**
- a hive founded over her: F6 "Hive here" has no town spacing, and a rolled or UFO founding can land on a wanderer;
- being brought into the world at her exact last place, inside;
- an old save from before WP-14, when the first verdict's finding 2 let minors walk in through a broken gate.

**Evidence.** `out/wp14-rv/probe/probe_c1.py`, seed 777. Logs 063222_7179, with the same S1 result in 062958_6756.

*S1.* An F6 hive, h3 (the Ribbed Mound, small, harvest), was founded through `H.found_hive(at=...)` 190 m from Port
Westgate's centre (town r 52), on top of four people:
- The party followers of 15 and 17.99 were put at the gate spot on the first tick: inside on 0 of 1200 ticks.
- The townsgirl of 15, not in the party, was inside on **1200 of 1200 ticks**. At the end she is hiding at
  [543.5, 103.4, 979.3], in the courtyard behind the shut seal-doors. The grown control is inside as well, as expected.
- A girl of 15 out of the world, whose last place was set in the courtyard, was activated by `NPCManager.activate` at
  [542.5, 103.4, 956.5], inside, and was inside on 100 of the next 100 ticks.

*S4.* Save and reload with a townsgirl of 15 in the Singing Ossuary's courtyard, as an old save would hold her:
- After the reload the NPC manager's own activation brings her in inside, and she is inside on **282 of 300 ticks**
  ([950.1, 55.5, 331.9] at the end).
- The party follower saved next to her is out from the first tick.
- The party follower waiting at the gate spot stays clear.

**Fix** (in WP-14's own `npcs.py` and `manager.py`):
1. Extend the backstop to every active person under ADULT, not just the party. Use the same cheap per-hive distance test,
   every tick or at 1 Hz. Anyone standing in a hive itself, or set down within MINOR_PAD, is put at its gate spot. Also run
   it when a founding stamps its chunks (`FoundJob._grow` / `stamp_loaded`).
2. In `NPCManager.activate`, for someone under ADULT: a place inside a hive plus MINOR_PAD (`at`, the exact last place, or
   the background's spawn) goes through `H.minor_place`, which gives the gate spot.
3. Add tests:
   - an F6 hive founded on a townsgirl of 15: out within a tick and never inside after;
   - a girl of 15 out of the world whose last place is in the courtyard: brought into the world clear;
   - an old save with a girl of 15 inside: clear after the reload.

### B. MINOR (test defect; coordinator focus 2): `sec_place`'s intermittent failure is the test choosing a cell the stamp already makes bone, not a Stamper inconsistency

**The cause.** `tests/test_hollow_plan_msg.py:526` picks the written cell as
`next((i for i in reversed(solid) if i != i_a and fin[i] != bone), solid[-1])`.
- When the chosen chunk has no second solid cell whose published block differs from bone, the code falls back to
  `solid[-1]`, which is a bone cell.
- After `_stamp_first` the world already holds bone there. `place_blocks` then reports `now` 0. That is `_write_block`'s
  correct 0, "the world holds it already", and the check fails.
- The chunk is `cand[len(cand)//2]`, taken over the stamp's chunks that are neither loaded nor saved at that moment.
  - With 4 or 5 candidates it picks (80, 94), three hdev_vine cells, and passes.
  - With 11 it picks (80, 95), and that chunk fails every time.
- How many candidates there are depends on what the earlier sections and the world's chunk loaders left loaded, so the check
  flips from run to run.

**Evidence.**
- *Runs on the merged trunk: 13, of which 5 FAIL.*
  - Every failure picked (80, 95), with 9 or 11 candidates: 062025_3977, 062227_4925, 064853_12311, 065513_14516,
    065609_14936.
  - Every pass picked (80, 94), with 4 or 5 candidates.
  - Python's hash seed does not decide it. PYTHONHASHSEED=2 failed twice and passed once; PYTHONHASHSEED=1 passed twice and
    failed once (chains 5 and 6). The outcome depends on how far the asynchronous chunk loading has got.
- *`out/wp14-rv/probe/probe_place_flake.py` (log 062320_5332)* runs the suite's own world and sections:
  - (A) Applying the published lists with the Stamper's own `apply()` agrees with the published cells read last-wins in
    every one of the stamp's 55 chunks: 0 cells differ, and no chunk holds two hives' lists.
  - (B) The only chunk where `i_b` falls back is (80, 95). It has 2 solid cells: hollow_bone 453 at [1285, 59, 1534] and
    hdev_cradle 476 at [1285, 58, 1534].
  - (C) The suite's own flow:
    - (80, 95): `i_a` is the cradle, `i_b` is the bone cell, `fin[i_b]` is 453, the world after `_stamp_first` is 453,
      and `place_blocks` returns now 0, queued 0, stamp 0.
    - (80, 94): `fin[i_b]` is 480, the world is 480, now 1.

**Fix** (follow-up branch, test only):
- Pick `i_b` only among cells whose published block differs from the block written. Either skip candidate chunks with no
  such cell, or write a block that differs from `fin[i_b]`, such as hollow_resin when `fin[i_b]` is bone.
- Choose the chunk independently of load timing, for example the first candidate in sorted order that has such a cell.
- The Stamper and `place_blocks` need no change. WP-16's growth can rely on the stamp's last-wins order.

### C. MINOR (test coverage, made by the merge): the two fast-travel guards hide each other, and the travel hand-off has no suite test

**The problem.** With 4ac9485 in, a follower under 18 is kept out of the hive by two guards:
- fast travel's own placement (`_place_companions`, plus the out-of-world member);
- the per-tick `npcs._minors_out`.

Each guard alone does the job, so `sec_minor_travel` cannot tell them apart.
- The repairer's mutation M1 (`_minors_out` off turns the suite red) was run before the hand-off existed and no longer holds.
- The out-of-world member's guard (travel.py:2017) is in no suite, and neither is the deck marker (finding 3).
  `test_map_creative` tests the marker on the land only; `probe_travel_patch.py` is a scratch probe.
- `_minors_out` is the only protection for a follower who has a hive founded round her or is saved inside one. My S1 and S4
  show it works there, yet nothing tests it.

**Evidence.** Two scratch trees, each run through `test_hollow_town_watch`:
- `out/wp14-rv/mutE`: travel.py's companion guard disabled with `if False and ...`, and the out-of-world guard replaced by
  `alt = None`. Result: ALL OK (064033_9071).
- `out/wp14-rv/mutF`: `_minors_out` returns at once. Result: ALL OK (064131_9473).

Both report "at its gate spot from the first tick (0.0 m, 0.1 m)".

**Fix.** Add tests that prove each guard on its own:
- (a) in `sec_minor_travel`, read the young companions' places right after `travel.finish_now()`, before any world tick,
  and add a party member of 15 out of the world whose `sm["pos"]` must come out clear;
- (b) a check of `_minors_out` without travel: a party follower of 15 put in the courtyard is at the gate spot after one
  tick;
- (c) the patch probe's marker checks, moved into `test_fast_travel` or `test_map_creative`.

### D. MINOR (flake in WP-14's own acceptance suite; pre-existing): `test_hollow_town_watch` `sec_minors`' last check

**What fails.** "The player out of the hive's reach again: nothing holds her (True) and she follows (< 8 m)" failed:
- once in my first four trunk runs, at 13.4 m (062102_4332);
- once in the builder's development runs, at 20.3 m (`runs/wp14/logs/045529_22744`, Dec 18).

The repair did not introduce it. Across the other recorded runs she ends 6.1-6.2 m from the player (about 22 of them).

**What I could and could not establish.**
- The trigger is not pinned down. Nothing below reproduced it:
  - 18 instrumented repetitions of the phase (`probe_follow_flake.py`: 063559_7907, 063725_8377, 063850_8638): she always
    followed to 6.1-6.2 m, with Follow on every tick, no refused walk, no teleport, and fear at most 0.13.
  - Six runs under PYTHONHASHSEED 1-6 (064950_12834 ... 065415_14283): all ALL OK.
  - Two mutant runs, in which `sec_minors` is unchanged: both OK.
  - In all, 1 failure in 12 trunk runs of the suite. It is not tied to the hash seed and is most likely load-dependent: the
    failing run was the first heavy run after the container restarted, while the other packages' builders were starting.
- The scenario is not held steady:
  - The final 600 ticks clear her fear once and then leave her brain free, whereas the calm phase before it holds fear
    down on every tick.
  - Her brain draws from `random.Random(hash(npc.id))` (ai/brain.py:59, which depends on Python's hash seed) and from the
    unseeded global `random` (74 calls in ai/actions.py).

**Fix.**
- Hold the phase as the calm phase does (fear down on every tick of the final 600), and print her action and position when
  the check fails.
- Alternatively, check that she is Following and within WAIT_R.

## 3. Runs (factory 380301b, `hrun wp14-rv`)

| suite / probe | result |
|---|---|
| test_hollow_plan_msg.py | 13 runs: 8 ALL OK, 5 FAIL. The only failing check is sec_place's "waiting for its stamp", always on (80, 95): 062025_3977, 062227_4925, 064853_12311 (HS=2), 065513_14516 (HS=2), 065609_14936 (HS=1). The passes, always on (80, 94): 062006_3793, 062044_4155, 062206_4780, 064835_12188 (HS=1), 064912_12423 (HS=3), 064932_12687 (HS=4), 065531_14627 (HS=1), 065550_14769 (HS=2). Everything else in the suite is green: every plan-message field, 27 518 bytes, never v1, grow_device ×3 (loaded / saved / never saved), place_blocks, the gone-chunk write kept, buds, API, band (finding B) |
| test_hollow_town_watch.py | 10 runs: 9 ALL OK (062339_5478, 062435_5715, 062527_5912; HS 1-6: 064950_12834, 065045_13511, 065139_13672, 065233_13861, 065327_14077, 065415_14283) and 1 FAIL (finding D, 062102_4332). All the C1 checks are green in every run: fast travel, noise, teleport_near, _tell, Follow, the catch-up |
| test_hollow_route.py | ok (062155_4698) |
| test_hive_v1_pin.py | ok (062204_4744) |
| test_hive_gen2.py | all v2 blueprint checks passed, 30 plans (064337_10189) |
| test_hollow.py | ALL OK, 147 s (064435_10391) |
| test_hollow_creative.py | ok (064702_11305) |
| test_fast_travel.py / smoke_server.py | ok (064741_11774) / ok (064816_12005) |
| first verifier's probes | probe_travel_minor: fixed (064227_9705); probe_minor_noise --open: fixed (064254_9895) |
| repairer's probe_travel_patch.py | ALL OK (064321_10096) |
| probe_place_flake.py (mine) | finding B (062320_5332) |
| probe_c1.py (mine) | finding A (063222_7179, 062958_6756) |
| probe_follow_flake.py (mine, 3 runs × 6 repetitions) | 18 of 18 fine (finding D) |
| mutations mutE / mutF (town_watch) | both ALL OK (finding C: 064033_9071, 064131_9473) |

## 4. Notes (not findings)

**Coordinator focus 1: what held under attack.**
- Fast travel to a visited hive with a party of several (15, 16, 17.99, 17.999 and 30).
- A party member out of the world.
- Party followers of 15 and 17.99 when a hive is founded on them.
- A party follower saved in the courtyard and reloaded.
- A follower waiting at the gate spot through a save and reload.
- Investigate with the gate broken: the verifier's probe and the suite.
- The verifier's probes against the code that was fixed.
- teleport_near, Follow, the party catch-up, Pursue and HollowSearch/_tell, all read in full.
- 17.999 ages past 18 during the run; the rules then bar her no longer, which is correct.

**Accepted deviation.** The repair's deviation 2, that a young walker may pass along a hive's outer wall inside MINOR_PAD,
is judged acceptable on its merits. She is outside the walls, no walk of hers aims there, and the rule that snapped her back
trapped her at the gate. In the first verifier's probe she walks along the pad for about 350 ticks after the arrival
(`fetch_food`, then `flee`) and is never inside.

**Coordinator focus 3: the growth API and the plan message, as WP-16 and WP-25 will use them.**
- `grow_device`, `_stamp_more`, `place_blocks`, `send_bud` and `plan_msg` are consistent.
  - The record, the consoles, the stamp published before the write, and `_stamp_first` all agree with the published lists.
  - Buds are quantised to 0.05.
  - The plan message drops grown slots.
- Contracts the callers must keep:
  - progress lives in `eco["growth"]["queue"]` entries `{slot|alcove, gr}`;
  - a kind can grow only if it is in `devices.KINDS` and has a block in `HOLLOW_DEVICE` (today the v1 kinds; the live kinds
    later);
  - the `len(hive["grown"])` cap is the caller's.
- Robustness notes:
  - `grow_device` changes `hive["grown"]` and the plan before `Devices.make`. If `make` raised, the slot would stay marked
    grown with no record.
  - `_stamp_more` does nothing when no stamp is published. Today that cannot happen, because the plan meta and the stamp
    arrive together.
  - `send_bud` does not check the alcove id.
  - `set_marker` keeps any integer deck y below the land inside a v2 hive, even one far below its deepest deck (cosmetic).

**Known reds not run here.** test_hollow_aliens (WP-23) and captive_mind's 30 s check (WP-24) belong to other packages and
were not touched by the repair.
