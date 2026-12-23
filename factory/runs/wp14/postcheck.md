# WP-14 post-merge fix (fp/wp14-r2): check

**Verdict: FAIL** (1 boundary, 3 minor).

- **Fixed at the root:** the re-verifier's findings 1-3. The C1 code holds under attack from six other sides.
- **Not fixed: finding 4.** The follower's last check in `test_hollow_town_watch.py` still fails at random. The cause is now
  traced, and it is in the test.
- **New random failures:** the fix's own new sections add two to the same acceptance suite.
  - On the branch itself, 2 of 7 runs of the suite were red.
  - Across 19 unforced runs of the branch's suite (7 on the branch, 7 on mutation trees, 1 on the trunk's code, 4
    instrumented), 5 failures came from the three causes.
- **A residual C1 path remains:** `npcs._birth` sets a newborn down at her mother's place. If the mother stands in a hive,
  the child is inside it until the backstop moves her on the next tick. It is a base-game path, rare, and confirmed in a
  constructed scene.

**What was checked.** fp/wp14-r2 at 8b5c1c3, five commits on top of the trunk `factory` 380301b:
- 489ee6d: the C1 code, in `sentient/sim/npcs.py` and `sentient/hollow/manager.py`;
- bfc9224 and 8b5c1c3: the town watch suite;
- 7016b02 and ecd2798: the plan message suite.

All five were read in full. The fresh detached worktree `.claude/worktrees/cf-wp14` was removed at the end.
- Runs: every one went through `plan/bin/hrun wp14-cf`, one heavy run at a time. Logs are in `runs/wp14-cf/logs/`.
- Probes: `out/wp14-cf/probe/` (`cf_c1_attack.py`, `cf_flake_diag.py`, `cf_flakeC.py`).
- Mutation trees: `out/wp14-cf/mut/` (M1-M10, built by `out/wp14-cf/mkmut.py`).
- The trunk's code with the branch's tests: `out/wp14-cf/before/`.
- Chains and the running log: `out/wp14-cf/chains/` and `out/wp14-cf/NOTES.md`.

## 1. Mechanical

- **Signatures.** All 5 commits carry an SSH signature (`gpgsig`). The signer key blob is the same ed25519 key as on the
  trunk's commits (380301b, ad2652b, 4ac9485).
  - Cryptographic verification is not possible here: the public key file is empty, and the signing helper refuses
    `-Y verify`.
- **Attribution.** All 5 commits end with both attribution lines.
- **owncheck.** CLEAN: 4 files, all in `allow.txt`.
- **Hygiene.** No `.pyc`. The worktree is clean.
- **Merge.** `factory` is an ancestor, so the branch merges as a fast-forward.
  - fp/wp21a is the only in-flight branch that touches the same files (`manager.py`). It merges cleanly with fp/wp14-r2
    (scratch clone, `merge --no-commit`).
- **Content boundaries.** A word scan of the added lines and of the `doc_delta.md` change is clean: nothing sexual or
  reproductive; no caul, pod, sac, strip or womb; no nudity or wetness words. No string a player sees was added: only
  docstrings and `errors.report` texts.

## 2. The re-verifier's findings

| # | finding | status |
|---|---|---|
| 1 | BOUNDARY C1: minors who are not followers are left in a hive (founding, `NPCManager.activate`, old save) | **fixed at the root** (2.1); one residual path, see 3.4 |
| 2 | `sec_place`'s intermittent check (a test defect) | **fixed, test only** (2.2) |
| 3 | the guards are not proved one by one; the marker is untested | **fixed** (2.3) |
| 4 | the follower's last check is flaky | **NOT fixed** (3.1) |

### 2.1 Finding 1: fixed at the root

**What 489ee6d does** (read in full).

- **`npcs._minors_out`** now covers every active person under ADULT.
  - It skips those in a Display Stand: the field refuses anyone under 18 (`CHILD_AGE` = 18).
  - It skips those the Hollow holds (`ahold`): `target_ok` already refuses minors.
  - `minor_zones` checks a circle of radius r + MINOR_PAD + 31 round (x + 0.5, z + 0.5). That circle always contains
    `route.minor_hive`'s own pre-test (r + 38 round x, z), so nobody who could count is skipped.
  - A hive new since the last look counts everyone young within its pad as set down. Ids are compared, a dead hive leaves
    the set, and after a reload every hive counts as new.
  - Before moving her, it finishes her action and clears `sleeping` and `sitting`.
- **`HollowManager.step`** calls `_minors_clear` in the tick a founding job adds a hive. This happens before the stamp queue
  and before `_send_entities`. `Session._tick` runs, in order: messages, npcs, hollow, then the send. `found_hive` does the
  same.
- **`NPCManager.activate`** redirects anyone under 18 to the gate spot when her place lies in a hive or its pad. "Her place"
  covers her last place, the caller's `at`, and her background life's spawn. `exact` is dropped, so nothing she was doing
  there is resumed.

**Tests and probes.**
- The re-verifier's `probe_c1.py`: ALL OK on the branch (`084627_30393`).
  - S1: a townsgirl of 15 has an F6 hive founded round her and is never inside in 1200 ticks.
  - S1: a girl activated at her last place in the courtyard comes into the world clear.
  - S3: party travel stays clear. S4: the reload stays clear.
- The new sections are green on every branch run that reached them.
- The trunk's code with the branch's tests fails them (`090237_7615`): the townsgirl is 13.1 m from the gate spot and
  inside, and inside again after the reload.

**Mutations.** Each one turns exactly its own check red:

| mutation | result |
|---|---|
| M1 activation redirect off | RED only at the activation check: 12.2 m, inside (`085240_2276`) |
| M2 founding-tick clearing off | RED only at the end-of-tick check (`085404_3528`) |
| M3 backstop party-only | RED at the backstop checks: townsgirl at 13.0 m (`085521_4030`) |
| M4 fresh-pad rule off | RED at the founding check: the one in the pad at 51.4 m, seen by the browsers (`085632_4430`) |
| M7 backstop off | RED x4; the reload stays green through the redirect (`090017_6835`) |

**Attacks from other sides** (`cf_c1_attack.py`; runs `090608_10292`, `092728_21044`, `094656_29199`, `094820_29672`):
- **SA: F6 founding on the game's own non-sync path.** The stamp is queued, not laid at once.
  - At the end of the founding tick the young (15, 17.99, and 15 in the pad) are clear and were never sent inside. The one of
    30 stays inside.
  - The gate spot cached before the stamp is identical to one recomputed on the stamped world (0.0 m apart).
  - In 300 ticks none was inside, none was stuck in a block, and none was moved again.
- **SB: girls of 15, 17 and 17.99 set down in v2 halls on decks 1, 2 and 3.** After one tick they stand at the gate spot
  (0.0-0.1 m) and are never inside in 100 ticks. The one of 18.0 stays where he was put. This passed in 3 runs.
- **SC: one of 15 set down in a v1 hive's core** stands at the gate spot after one tick.
- **SE: `activate(at=courtyard, ground=True)`** (an expedition's path) gives the gate spot.
- **SF: creative mode capsule release** into the courtyard gives the gate spot.

Pursue, `follow_hold`, `teleport_near`, `Action.go`, the waypoints, and the collar's and field's age rules were read again.
The admin's drag and `teleport_player` are handled before `_minors_out` in the same tick.

### 2.2 Finding 2: fixed, test only

- **The stamp order.** `Stamper.apply` lays a chunk's cells in list order, so the last write for a cell wins
  (`stamp.py:389`). The re-verifier's probe (A) still finds 0 cells that differ in 55 chunks (`084735_31200`).
- **Why the flake cannot recur.** The written block now always differs from the block the stamp lays at that cell (bone,
  or resin over bone). After `_stamp_first`, `_write_block` therefore writes on any chunk.
- **Runs.**
  - `test_hollow_plan_msg` is ALL OK in 5 of 5 branch runs, on chunks (76, 92) and (76, 93).
  - It is ALL OK on the trunk's code with the new test (`090354_8225`).
  - M8 (`_stamp_first` off) turns the stamp-first check and the new last-wins check red (`090134_7224`). The test still
    guards the behaviour growth builds on.
- **Remarks.**
  - The last-wins check cannot tell first-wins from last-wins on this hive, because no list repeats a cell. The fixer says
    so; it remains a useful equality check.
  - The chunk is still `cand[0]` of the chunks not yet loaded, so which chunk is used still depends on loading. The result
    no longer does.

### 2.3 Finding 3: fixed

- **M5** (travel's companion guard off): RED only at the new before-any-tick check, with the companions at 10.0 and 9.2 m
  in the pad. The first-tick check stays green because the backstop catches them (`085746_5750`).
- **M6** (the out-of-world member's guard off): RED only at the before-any-tick check, with the member at 7.5 m
  (`085901_6414`).
- **M7:** red at `sec_minor_out` (above), so the backstop alone is proved.
- **M9 and M10:**
  - M9 (the deck's y not kept): RED at `sec_marker`'s marker check (`090154_7385`).
  - M10 (`_wild_target` keeps the deck's y): RED at its journey check, target y 53 against the land at 79 (`090216_7503`).
- **Placement of `sec_marker`.** It sits in `test_hollow_plan_msg`, not in `test_fast_travel` or `test_map_creative`,
  because those files are outside `allow.txt`. That is acceptable.

## 3. Findings

### 3.1 Finding 4 not fixed (minor): the follower's last check still fails at random; the cause is in the test

**The failure.** `084500_28242` (PYTHONHASHSEED=3; two later runs with the same hash seed passed, so it is random, not seeded):

> FAIL the player out of the hive's reach again: nothing holds her (True) and she follows (3.6 m from the player after 430
> ticks; Follow on 0 of them; doing: call_help at [1027.5, 58.0, 305.5])

**The cause** (traced with `cf_flake_diag.py`). `CallForHelp` is offered only to someone the situation module believes is
shut in (`brain.py:515`: `situ["encl"]` set and captivity belief b >= 0.3). The test builds that belief itself, in two places:
- **The "far behind" step.** It sets `young.pos = spot + (220, 0, 40)` at the gate's height: a raw coordinate, not a place
  to stand. When the situation look falls inside the roughly 20 ticks before the catch-up moves her, she is "trapped".
  - `090433_8617`, tick 4141: action `escape`, b 0.41, cues {shut 0.6}, encl {cells 1, sky 1.0}.
  - The belief is carried into the final phase: b 0.45 at tick 4163.
- **The player's "out" spot,** 24 m east of the gate spot, lies in what the flood fill counts as an enclosure.
  - `090640_10560`: she starts `call_help` at [1033.7, 59.0, 313.5], trapped, b 0.52-0.59, encl {cells 127-142, breaches 12-13}.
  - That run passed only because she had already been within 8 m for 40 ticks.

The fix in bfc9224 holds fear down and renews the follow commitment. Neither touches the captivity belief or the enclosure.
Its new failure message names the action, and that is what exposed the cause. The re-verifier's 13.4 m and 20.3 m failures
fit the same mechanism.

**Fix** (test only):
- Put her far behind on a standable cell (`nav.nearest_standable` or `npcs.teleport_near`).
- In the final phase, also clear her captivity state on every tick (`young.situ = None`, `young.d.pop("captive", None)`),
  the way the phase already clears fear. Alternatively, choose an "out" spot whose flood fill reaches `situation.CAP`.

### 3.2 N1 (minor, introduced by 8b5c1c3): `sec_minor_founded` aborts at random

**The change.** The girl out of the world used to be one of the actors, released with `npcs.release`. 8b5c1c3 takes her from
`away_one(tid)` instead: a record of the start town that is already out of the world.

**Why it aborts.** The section ticks 200 times with the player at the town's centre, so every resident can be in the world.
`away_one` then returns None, and the section returns at its precondition:

> FAIL four people in the world and one out of it, ... (4, None; ...)

- Seen in 3 of 19 runs: `085128_1886` (the plain branch), `085521_4030` (M3) and `090237_7615` (the trunk's code).
- When it aborts, none of the founding-tick checks and none of the activation check run. They are the only proof of
  `_minors_clear` and of the fresh-pad rule. The suite turns red rather than silently green.

**Fix:** take her from any town's records, or call `actors(5)` and release the fifth as bfc9224 did.

### 3.3 N2 (minor, introduced by bfc9224): `sec_minor_reload` "the one of 30 comes back where he was saved (None m)"

**What is known.**
- Seen once in 19 runs (`085128_1886`).
- Not reproduced in 6 instrumented runs: in each, the actor of 30 was back at tick 18.
- It is not caused by N1: the 2 runs that force N1 (`cf_flakeC.py`: `094020_26159`, `094153_26748`) still bring him back at
  tick 18.

**Not established: the cause.** A plausible exposure: `young_folk` does not filter by sex, so "the one of 30" can be an adult
woman (n473 in `094020_26159`) left in a hive's courtyard across a save. The hive may legitimately act on her, and the check
does not allow for that.

**Fix:** make the control a man (`sex == "m"`), and print his record's state in the failure message.

### 3.4 N3 (boundary, residual C1 path; pre-existing in the base game): a newborn is set down inside a hive for one tick

**The code.** `npcs._birth` calls `self.activate(nid)`, which applies the redirect, and then sets `c.pos = list(m.pos)`.
That puts the child at the mother's place, after the redirect has run. `_birth` runs at the end of `npcs.step`, after the
tick's `_minors_out`.

**Confirmed** (`094820_29672`, scene SD). The mother stands in a hive's courtyard and her home's place is loaded.
- At the end of the birth tick the newborn (age 0) is at [1545.5, 71.0, 1003.5], inside the hive.
- On the next tick the backstop moves her alone to the gate spot.
- The browsers see her inside whenever the birth falls on a tick with a send. The send runs every second tick; in this run
  it did not fall on one.

**Who can reach it.** Births do not happen while a woman is held in a device (`devices.update_held` skips the generic body
tick). They can happen for:
- a released, "loose" captive whose paused pregnancy comes due;
- a pregnant adult who walks into a hive.

Rare, but it breaks "no one under 18 is ever set down in a hive". The fixer saw it and left it.

**Fix** (WP-14's `npcs.py`). In `_birth`, do not move the child to the mother's place when
`H.minor_place(c, m.pos) is not None`: leave her where `activate` put her, or out of the world until the mother is clear.
Add a check.

The underlying question, a birth by a released captive inside a hive, is a boundary-1 matter for the coordinator.

### 3.5 Other observations (not findings)

- **`test_town_safety` is red at random on both trees, in different scenes.**
  - Branch: 1 red in 2 runs, the raider scene's "a guard goes for it" (`092212_17220`).
  - The trunk's code: 1 red in 2 runs, "a hunt is broken off at the town's edge" (`091024_11923`).
  - The raider scene has been red only on the branch: 3 of 5 runs counting the fixer's, against 0 of 3 on the trunk. In this
    world nobody is within a hive's minor circle (the hive is 454 m away), and the new code draws no random numbers. Not
    attributable to WP-14; worth watching.
- **The gate spot's y.** Its y is `cell + 0.02` while the block's top is at `cell + 0.125` (a thin top layer). This is the
  same convention `teleport_near` uses everywhere, and no NPC got stuck in SA's 300 ticks.
- **Ping-pong between two hives.** It would need two pads to overlap. Since `HIVE_GAP` is 16 m between extents and
  MINOR_PAD is 8 m, it is only theoretical.

## 4. Runs (fp/wp14-r2 8b5c1c3 unless marked; `hrun wp14-cf`)

| suite / probe | result |
|---|---|
| `test_hollow_plan_msg.py` | ALL OK x5 (`084258_26553`, `084437_27640` HS=2, `084803_32088` HS=5, `094448_27630`, `094627_28628`); trunk code + new test ALL OK (`090354_8225`) |
| `test_hollow_town_watch.py` (branch) | 7 runs, 5 ALL OK (`084318_26775`, `084824_32274`, `085000_1084`, `094315_27130`, `094510_28233`). 2 FAIL: `084500_28242` (3.1); `085128_1886` (N1 and N2) |
| `test_hollow_town_watch.py` M1-M7 | each RED at its own guard's checks (2.1, 2.3). M3's founding section was aborted by N1 |
| `test_hollow_town_watch.py`, trunk code + new tests | FAIL 4: the new C1 checks, plus N1 (`090237_7615`) |
| `test_hollow_plan_msg.py` M8-M10 | each RED at its own check (2.2, 2.3) |
| rv `probe_c1.py` | ALL OK (`084627_30393`) |
| rv `probe_place_flake.py` | (A) 0 of 55 chunks differ; (B) the old fallback only on (80, 95) (`084735_31200`) |
| `cf_flake_diag.py` x4 | ALL OK x4; the traces behind 3.1 (`090433_8617`, `090640_10560`, `091241_12802`, `092608_19624`) |
| `cf_flakeC.py` x2 (N1 forced) | the founding section aborted as designed; the reload's one of 30 back at tick 18 both times (`094020_26159`, `094153_26748`) |
| `cf_c1_attack.py` x4 | SA, SB, SC, SE, SF OK; SD shows N3 (`090608_10292`, `092728_21044`, `094656_29199`, `094820_29672`). Some setup failures were in the probe itself (fixed between runs) |
| `test_hollow_route.py`, `test_hive_v1_pin.py` | ok (`084753_31942`, `084801_32055`) |
| `test_hollow.py` | ALL OK, 139 s (`091400_13360`) |
| `test_hollow_creative.py` | all checks passed (`091623_14626`) |
| `test_hive_gen2.py` | all v2 blueprint checks passed, 30 plans (`091704_14984`) |
| `test_fast_travel`, `smoke_server`, `test_map_creative`, `test_hollow_saves`, `test_collar`, `test_explorers`, `test_captivity`, `test_npc_life` | all rc 0 (`091800_15292` .. `092106_16878`) |
| `test_town_safety.py` | branch: rc 0 (`090805_11307`), rc 1 (`092212_17220`); trunk code: rc 1 (`091024_11923`), rc 0 (`092409_18141`) |

## 5. Notes

- **Coordinator focus 3** (the growth API and the plan message): unchanged by this fix and consistent. `grow_device`,
  `_stamp_more`, `place_blocks` / `_stamp_first` and `send_bud` were all checked. The new last-wins check documents the stamp
  order growth relies on. fp/wp16 touches neither file.
- **Travel hand-off 4ac9485:** correct. Each part now has a check that fails without it (M5, M6, M9, M10). The cosmetic
  remainder (any integer deck y below the land is kept) stays with travel.py's owner.
- **Known reds of other packages** were not run: test_hollow_aliens (WP-23) and captive_mind's 30 s check (WP-24).
