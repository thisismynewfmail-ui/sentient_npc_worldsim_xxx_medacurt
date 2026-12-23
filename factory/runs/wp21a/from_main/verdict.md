# WP-21a verdict (adversarial verification) - FAIL

Package: WP-21a, the first agent of WP-21 (panel v2 integration, guard v2, the session clock, the RX rule, the alarm
door, the fuzz). Branch `fp/wp21a` at `57a0ec7`, base `factory` `380301b` (the factory tip: a fast-forward).
Verifier worktree: `.claude/worktrees/v-wp21a` (detached at `fp/wp21a`), base worktree `.claude/worktrees/v-wp21a-base`
(detached at `380301b`). Every run went through `hrun` as `wp21a-v`; logs in `runs/wp21a-v/logs/`; probes, their outputs
and the mutation runner in `runs/wp21a/verify/`.

## What I expected a corner-cutting builder to have skipped (written before running anything)

1. Suites outside the acceptance list that the framework change touches (the background cursor calls every kind's
   `bg`, which this package now wraps; the "done" ask is a new caller of the Cantor).
2. The session clock's bound for crowned kinds (a crown walks her back), and goal sessions (F4).
3. "No body field worse after a release" (D4) checked only on blood, not on pain or effects.
4. Creative mode on every free path, not only the ones the test picks.
5. The fuzz run on one seed only (the rotating seed is the point of plan 5.6).
6. Framework rules without a failing mutation.

Items 1-5 turned out to be real; see the findings.

## Mechanical gates - all pass

* 8 commits, each signed (`gpgsig` present on all 8), each ending with the two attribution lines.
* `owncheck.py --base factory --head HEAD --allow runs/wp21a/allow.txt`: CLEAN (14 files). `dev_frame.py`/`dev_dynamo.py`
  touched only for the alarm door (reported); `tests/test_hollow_capsule_place.py` added under the coordinator's rule
  (the integration's KeyError 'actions' crash fixed; its "pinned exactly" failure is on the base too - reproduced).
* `merge-base factory HEAD` = `380301b` = factory tip: fast-forward, no conflict. No `.pyc` in the diff or the tree.
* No boundary word in any added string (scanned the diff's string literals and the doc delta).

## Suites re-run (wp21a-v)

| suite | branch | base / note |
|---|---|---|
| test_hollow_panel.py --unit | rc 0 (3 s) | |
| test_hollow_panel.py --world | rc 0, 262.6 s: 133 devices, 34 groups, 133 opened, 2,204 live updates, specs 3,367-4,911 B, 10 releases end to end | |
| test_hollow_controls_fuzz.py (today's seed) | rc 0, ALL OK 45 s; 2 PEND (WP-22) | |
| test_hollow_controls_fuzz.py FUZZ_SEED=12345 | **rc 1**: `I-TRAP: tk_lab's trap stop 'bleed' offered with someone on it` | finding 5 |
| test_hollow_controls_fuzz.py --full, FUZZ_N=6 | rc 0, 7.6 s; 4 PEND (berth free, frame halt, loom free, cradle free - WP-22) | |
| test_hollow_safety.py / --unit | rc 0 (55 s; 20,096 junk verbs reach nothing) / rc 0 | |
| test_hollow_creative.py | rc 0 (55 s) + `PEND I-ALARM creative, a crowned worker freed ... alarm 0.35, freed count +2` | finding 3 |
| test_hollow_body_devices.py, test_hollow_work_devices.py | rc 0 / rc 0 | |
| test_hollow.py | **rc 1**: `KeyError: 'occ'` at line 1079 - the suite stops there | finding 6; with the builder's 2-line patch (scratch copy): rc 0, 159 s |
| test_hollow_background.py (wave-gate light, not run by the builder) | **rc 1, 10 FAIL** (twice; 9 deterministic) | base: rc 0 (0 FAIL), then 1 FAIL (B6 timing only) - finding 1 |
| test_hollow_capsule_place.py | 1 FAIL "pinned exactly where the device holds her" | base: the same 1 FAIL |
| test_hollow_plan_msg.py | 1 FAIL sec_place stamp-queue | known intermittent red |
| test_hollow_aliens.py | 3 FAIL, seed 777 section 2 (the Keeper's order) | base: the same 3 FAIL - known red (WP-23) |
| test_hollow_framework2, _saves, _holds, _captive_mind, _town_watch | rc 0 each | |
| light / Node: registry, words, devices, panel_client, panel_math, hive_v1_pin, economy, cantor2, logistics, lines, people --no-browser, ufo_client, factory_client, standins, biomech | rc 0 each | |

## Probes (runs/wp21a/verify/)

* `p06_junk.py`: 25,740 junk messages a kind (frame, dynamo, loom, orrery, tk_lab, tk_ward) through
  `Devices.on_message` - every message type, junk pos/slot/focus/tab/a/arg/ph/op/name/q/page/cfg/rid: no exception, no
  kind effect reached (spies), no error reported, no record changed (tk_lab: only its lock's lazy clue). PASS.
* `p04_clock.py`: echo, memory, cocoon (v1 rows 1 / 1 / 48 gh), v2 loom/dynamo (8 gh): end_t set and mirrored, ease
  and one "done" ask at the end, the bound at end + 25 clock s, set down at the stand; cradle, berth, rest, frame: no
  clock. As designed (see findings 4 and 7 for what follows the bound).
* Player presets: `player.json` round trip cleans (8 a kind, built-in names and unknown kinds dropped). PASS.
* Mutations (`mutate.py` on a scratch export): removing give_back in `_leftovers`, the in-world bound, the alarm door
  in `on_freed`, the bg clip, `free_person`'s refusal, `end_t` at put, or `lower_end`'s only-lower each turns its panel
  section red. Removing the `hold_marks` guard after `on_free` in `_leftovers` stays green (finding 9).

## Findings

### 1. BUG (MUST) - test_hollow_background.py regresses: 0 failures on the base, 9-10 on the branch

`tests/test_hollow_background.py` (WP-17's suite; in plan 4.3's light gate) was not run by the builder. Branch: 10 FAIL
(B2 loom closed form, EQ along the day x2, EQ end of day, EQ same women, sec_eq TypeError, B4, sec_b4 TypeError, RL
junk, B6 timing); base `380301b`: 0 FAIL, and on a rerun only B6's timing (machine load). Merged with `fp/wp22` (a
scratch merge, removed) it still fails 7 functional checks (B2, sec_b2 "cannot pickle 'module' object", EQ end of day,
EQ same women, sec_eq, sec_b4 IndexError, D6); `fp/wp22` alone fails only the timing checks.

Root cause shown (`p01b_bg_b4.py` / `.out`): the session clock's out-of-world "done" (`_session_bg` ->
`Devices.session_out_bg` -> `_ask_done` -> `cantor.ask(H, hive, dev, nid, "done")`) reaches the v1 Cantor's floor ask,
which treats "done" as "to recovery" and, for a woman out of the world, moves her at once (`cantor._order` ->
`put_record(nid, to, None)`), choosing the destination with `random.shuffle` (`_free_dev`) and the slot with
`Devices.free_slot`, which ignores the background's reservations (`dev["res"]`). In B4: `put_record w20 h1:cradle:800`
at +61 s although that cradle's only slot was reserved for w27's pending move (`res ['w27']` -> `None`); w27's move is
dropped at its ETA and she never leaves her berth. The same instant, random, unbudgeted moves bypass the test's frozen
Cantor and WP-17's I/O budget (the EQ and RL failures). B2: the v2 loom's 8 gh shift now stops her strain at 8 gh
(0.3009 instead of the closed form's 0.5000 at 12 gh) - a design consequence whose test expectation WP-17's owner must
restate.

Fix: (a) the session clock must not make instant v1-Cantor moves in the background - e.g. ask "done" only where the
Cantor takes it as a request for its next decision (WP-22's `ask_v2` remembers it), or route an out-of-world move
through `background.move` (reserved slot, I/O budget); and make `Devices.free_slot` honour `background.reserved`
(`dev["res"]`) so no other hand takes a reserved slot; (b) re-run `test_hollow_background.py` on the branch and merged
with `fp/wp22` until only the load-timing checks can fail; (c) hand B2's (and any other intended) expectation change to
WP-17's owner / the coordinator as an exact patch, as was done for test_hollow.py.

### 2. BOUNDARY (MUST) - freeing a crowned worker through her panel leaves her in pain and sedated (D4's extended I-RX)

`p02_crown_free.py` / `.out`: loom and dynamo, a crowned woman, "free" through the real door: head pain 0.0 -> 0.55,
`["sedation", 0.4, 60.0]` added, `hollow_scar` 0 -> 0.495 (survival and creative alike). `Devices._release` calls
`holds.crown_off(..., why="prised", by=player)` after `_let_go` - outside the RX guard - and that prise convulses her
(`ache(head, 0.55)`, sedation). Audit D4: "no body field is worse after a release than before it"; a release verb
that leaves her with a crushing headache is the same harm D4 names for the Memory Loom's nosebleed. None of the tests
can see it: `hold_marks` covers blood, water, food, air, temperature, toxin and wounds only; the fuzz's `body_worse`
(I-RX, S3 - which frees three crowned walkers and calls it good), `sec_rx` and `--world`'s release check compare blood
and the floor vitals only.

Fix: on a device's release the crown must come off without the prise's convulsion and alarm (a quiet reason in
`holds.crown_off` that still gives the player the inert crown and lets her belief go - WP-23's file: coordinator
routing, or a coordinated ownership amendment), or the release path must hold her whole body (part pain, effects,
consciousness) to its pre-release mark after the crown step; and I-RX's comparisons (`hold_marks`/`body_worse`, sec_rx,
S3, --world) must include part pain, sedation/effects and consciousness so this cannot pass again.

### 3. BOUNDARY (MUST) - creative mode: a crowned worker's free raises the hive's alarm (F-6, I-ALARM)

`p02_crown_free.py` creative rows: alarm 0.35 and the freed count +1 (`holds._alarm` writes `hive["alarm"] += 0.35`
past `alarm.raise_alarm`); creative suite line 45: `PEND ... the hive's alarm 0.35, its freed count +2`. The creative
I-ALARM pass deliberately picks a device whose free prises no crown and prints PEND for the crowned case instead of
failing; its survival control accepts `alarm >= 0.35` while it observed 0.70 (one woman raising two alarms, two
"freed" minds calls). F-6/I-ALARM ("creative mode raises nothing") is not met for loom and dynamo workers; the doc delta
says nothing is raised.

Fix: route `holds._alarm` through `raise_alarm` and skip it when the crown comes off with a device's release (WP-23 /
coordinator, as the builder proposed); until then the creative check must fail, not PEND; the survival control must
require exactly 0.35 for one woman.

### 4. BUG - the F3 bound holds nothing for crowned workers

`p05_crown_bound.py` / `.out`: a v2 loom or dynamo shift (8 gh) runs out with nobody to move her; at end + 0.5 gh
`_bound_out` releases her ("bound") with the crown still on (`_release` prises it only for freed/rescued); the
crown's `_assign` at once picks the same device (`{'k': 'device', 'dev': 'h1:loom:901'}`) and the crowned walk ends in
`Devices.put` - a fresh 8 gh session (`new_end_s 400`). "The restraints open and she is set down at the stand" (audit
F3) becomes a 25-clock-second pause between shifts.

Fix: at the bound, take the crown off quietly (a QUIET reason) or set its task to stand idle (`holds.crown_task(...,
{"k": "idle"}, hold=...)`) until the hive moves her (her order kept); add a sec_clock case for a crowned kind.

### 5. BUG - the controls fuzz fails on other seeds (I-TRAP false positive from the walk's own fill)

`FUZZ_SEED=12345`: `FAIL tk_lab ... I-TRAP: tk_lab's trap stop 'bleed' offered with someone on it` (log
`100529_4758`, reproduced alone `100631_5266`). Cause (`p08_trap_seed.py`): the walk's "fill" lever puts a woman in
through `hollowstand.hold_in` without the push a real `Devices.put` makes (`touch(dev, now=True)` ->
`panel.on_push`), so the browser's offers are the stale ones made while the device was empty; with that push added
the same 60 walks fail 0 times (the engine itself re-checks the trap rule at receipt). Since the seed rotates by date
(plan 5.6), the default run goes red on some days.

Fix: fill through `Devices.put`/`put_record` (or touch the device after the fill), or judge I-TRAP on offers computed
afresh; run the fuzz over a spread of `FUZZ_SEED`s before handing back.

### 6. BUG / BLOCKED (coordinator) - test_hollow.py, an acceptance suite, is red on the branch

`KeyError: 'occ'` at `tests/test_hollow.py:1079` (the v1 panel read) - and the crash ends the suite there, so all of
test_hollow.py after that point is not run. The file is WP-08's; the builder's 2-line patch
(`runs/wp21a/test_hollow_panel_check.patch`) is a faithful v2 rewrite (pv 2, her name in `h.who`, `a.free` enabled).
Fix: the coordinator amends the ownership (or applies the patch at merge) before WP-21a merges. Verified: a scratch
export of the branch with the patch applied runs `tests/test_hollow.py` rc 0, ALL OK in 159 s (log `102840_14878`).

### 7. MINOR - F4's second half is not done (the coordinator assigned F4 to WP-21a)

"An eased goal session counts as complete for scheduling" has no framework hook; the builder deferred it to WP-21b.
Meanwhile F-1 cuts the v1 Memory Loom and Echo Cistern at their 1 gh row caps (`READ_H` is 1 gh only unshielded at full
power) and nothing marks the eased reading done (`p09_memory_goal.py`: bound at 75 s, `taken.read` None); the v1 exit
rule ("read") and the doctrine's wants still see a reading to do - a second session and a second set of memory gaps,
exactly what audit F4 warns of. Fix: a framework hook at the session's end (e.g. `Kind.session_done`, default none;
memory/echo mark their goal) or leave goal kinds off the row cap until their `session_s`/`exit_t` land.

### 8. MINOR - register wraps only a kind's own bg

`register` wraps `cls.__dict__["bg"]` only; a kind whose bg comes from an unregistered base runs past her end out of
the world (`p07_bg_inherit.py`: 400 s run against a 100 s end; the own-bg twin stops at 100 s). sec_register's "every
registered kind's own bg is held" passes vacuously for such kinds. Fix: wrap the resolved bg (`getattr(cls, "bg")`
unless it is `Kind.bg` or already wrapped); test an inherited one.

### 9. MINOR - the RX guard's on_free half is untested

Mutation M6 (no `hold_marks` after the hooks in `_leftovers`) leaves sec_rx green: the rogue kind only harms in
`give_back`, which `Devices.give_back` guards by itself. Fix: a rogue `on_free` in sec_rx.

### 10. MINOR - the doc delta overstates

`doc_delta.md` section 4: "with the player in creative mode nothing is raised" and "no body field worse after a
release than before it" are untrue for crowned workers today (findings 2, 3). Fix the code or the text.

## Not findings (checked)

The guard on the v2 offers (refusal order, junk args and phases), routing of all seven messages, `step`/`push`/
`send_panel` to the engine, register's compile and harm_name demotion, the session clock in and out of the world (end
set, mirrored, only lowered, ease + ask, bound, lazy end for old saves - test_hollow_saves), `free_person`'s refusal
and `free_panel`, `debug()` counters, `hdev_presets`, the alarm door for on_freed / frame halt / dynamo jam, the
dynamo's jam with the release open on a jammed drum (F6's second way), F-4 (validator) and F-8 (stand-in up-dials),
I-CARE's own-effect checks including FAILED decks; the I-CARE hive-answer PENDINGs are F1(2)/(3) (WP-22's) and are
routed.
