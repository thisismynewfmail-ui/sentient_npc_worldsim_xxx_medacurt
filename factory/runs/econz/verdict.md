# WP-ECONZ - the economy closer of phase I-C (ECON) - verifier's verdict: FAIL

Verifier worktree `.claude/worktrees/v-econz` (detached at `fp/econz` = 8551129; base `factory` = 380301b, which the
branch contains - the merge is a fast-forward). A second scratch worktree `.claude/worktrees/v-econz-base` (detached at
`factory`) ran the same probes for comparison. Every run through `hrun econz-v ...` (logs in `runs/econz-v/logs/`);
probes in `runs/econz/verify/`. Nothing committed; the builder's branch untouched; both worktrees clean and removed.

## Summary

The package is substantial and mostly right: owncheck CLEAN (6 files), all 12 commits signed and attributed, every
acceptance suite green here (light and heavy), the remote tier at ECONOMY 9.1's 120 s, the WP-05/closer expected
failures turned into checks with good margins, and the window's clock rules exact across beat sizes (D6's 3-day hive:
every deck's dark/lit event at the same clock time at 20 s and 120 s beats). It fails on one real bug the event window
introduces (a band-boundary chatter that runs the window into its 4000-event guard every beat), on item (c) left
incomplete for a ward whose warmth is care but which holds without power (the audit D3 case itself - the economy suite
even asserts it), and on item (a) done for the power side only (the stocks' demand and the care draws still read the
end-of-beat occupancy over the whole beat). Five smaller items follow.

## Findings

### 1. [bug - MUST] A deck at the SHED/DIM boundary makes the window chatter: 4000 events a beat, then a wrong fallback
* File: `sentient/hollow/economy.py`, `_Window._next` / `_fire` / `run` (the band crossing at `BAND_LO["dim"]` = 0.3).
* What: in SHED the deck's shed <= 2 kinds idle (need drops), in DIM they draw. When the trunk's supply lies between the
  two needs - the ordinary brown-out equilibrium SHED exists to reach - the slope is negative in DIM and positive in
  SHED, so at 0.3 every event is followed by another a few nanoseconds later (a sliding mode the closed form does not
  handle). The window runs to `STEPS_MAX` = 4000 events, notes "[hollow] the power ledger of h1 took 4000 events in one
  beat", and applies the last rates to the rest of the beat. factory's per-beat bands toggled once a beat at no cost.
* Evidence: `verify/p1_zeno.py` (3 devices: a stand-in generator, two shed-1 holders on deck 1, bank 0.305, no cells):
  1102 / 1002 / 2002 window events a beat at 1 / 20 / 120 s beats, 14.5 / 14.9 / 23.7 ms a beat (worst 67 ms),
  66 notes in 240 near beats; the same hive on factory (`p1_zeno_any.py` in `v-econz-base`) 0.32 / 0.16 / 0.22 ms. The
  fallback changes the outcome: after 240 s the 120 s run ends at banks [0.2942, 0.9975, 0.9975] against [0.3, 1.0,
  1.0] at 1 s beats. On B6's 267-device stand-in (`p1d_zeno_cost.py`, the window's generation pinned between the two
  needs, deck 1 at 0.3002): 135-535 events a beat on average, a worst near beat of 160-164 ms of CPU against 2.8 ms
  (B6's near bound is 8 ms).
* Fix: give the boundary a closed form - when the slope's sign flips across a band floor, hold the bank at the floor and
  run the shed kinds at the fraction that balances the deck (Filippov sliding mode), or add hysteresis (SHED -> DIM only
  at 0.3 + a margin); never take a zero-length event twice in a row. Add a check: a deck held at 0.3 with the supply
  between the two needs - a bounded number of events a beat, the same banks at 1 / 20 / 120 s beats, no note.

### 2. [boundary - MUST] Past the care reserve a spring-held comfort ward keeps its women on a dark, cold deck (item (c), audit D3)
* Files: `sentient/hollow/economy.py` `_dark_pass` (`if fed[d0] or not sp.get("care"): continue`), `_Window._holders`
  (only `needs_power` holders in `self.decks`); `tests/test_hollow_economy.py` sec_d3 (asserts "the spring-held ward
  holds" after the reserve is spent); the doc delta says "no woman stays in an unpowered care device".
* What: ECONOMY 2.6 makes the Shelf Wards' warmth care ("must stay warm"); audit D3's own example is "the spring-held
  niches keep their women in a cooling dark deck until a black start"; the coordinator's (c) and binding text: "once the
  care reserve is spent no woman stays in an unpowered care device on a FAILED deck ... she is moved to warmth, never
  left". The window lets go of powered holders only, and `_dark_pass` lets out only `care` kinds, so a comfort kind that
  holds without power (the Shelf Ward's springs; the suite's own stand-in `sx_ward`) keeps its women in the cold for as
  long as every deck stays dark.
* Evidence: `verify/p2_ward_cold.py` (sx_ward with 4 women on deck 1, a berth, a cradle and a cocoon, every deck dark,
  nothing generating, the reserve and a cell): the cells run dry at 9.26 gh; at 12 gh (20 s and 120 s beats) and 24 gh
  (one-day steps) deck 1's heat is 0.001, its care fed 0.0 (`care_f` [0.0, 1.0, 1.0]), and all four women are still
  `held` in `h1:sx_ward:100`; the berth's and the cradle's women were let out to lit pens. (In the world - `p8` - a
  care kind's woman is let out and set down with no order to a lit pen when no ward is free: left to the castes.)
* Fix: past the reserve (`fed[d]` False) treat every comfort kind (`_comfort(sp)`) like a care kind - out of the world let
  out to a ward or a lit pen (past its room), in the world set down with an order (or a routed hand-off to WP-23); let
  the window release unpowered comfort holders when the cells run dry; change sec_d3's assertion and add a D6/econz
  check with a comfort stand-in that holds without power.

### 3. [bug - SHOULD] Item (a) on the consumers' side: the stocks' demand, the care draws and the other lines still read the end-of-beat occupancy over the whole beat
* File: `sentient/hollow/economy.py` `_settle` (`occ = occupancy(H, hive)` after the window) -> `_demand`,
  `held_counts` (gel, drinking water), `lines_settle` (torque, rhythm, flow, temper, nerve, calm targets), `_water`.
* What: the window counts each woman in her old place until her ETA (power, heat, RELEASE's order) and `_adapt` uses
  each place's occupant-hours, but the stocks' rationing debits `rate x n_end x h`: a woman landing late in a beat is
  charged in her new place from the beat's start (a one-day step: the whole day); one let out early is charged nothing.
  The non-stepped devices are also worked by the cursor at the end-of-beat power factor. Latent with today's live kinds
  (no v1 holder eats a stock; only the gel/water care draws move), but every v2 eater (orchard, palate, galvanic,
  orrery ...) will consume by beat size - against "one set of rules at every tier".
* Evidence: `verify/p3_demand_landing.py` (a woman moved to a salt eater, ETA 199 s, 240 s run): salt debited 2.52 at
  1 s beats (expected ~2.46), 3.6 at 20 s, 7.2 at 120 s beats.
* Fix: weight `_demand`'s per-device quantity and `held_counts` by `win.occ_hours(dev, n_end)` (the flows the window
  already records), take the instantaneous lines' targets piecewise over the window's events (or at least document the
  residue); report.md and the docstrings should not claim the settle reads "who was where over the beat" for these.

### 4. [minor] B6's bounds loosened past ECONOMY 9.6 instead of the far beat getting cheaper
* File: `tests/test_hollow_background.py` `_b6` (far mean <= 6 -> 8, max <= 12 -> 16; the 120 s remote beat max 12 -> 24).
* What: the coordinator asked (e) to give the far-beat check "real headroom". The settle alone fell to 0.92 ms (was
  1.8-2.9), but the window and the turns took it back: the far beat costs what it cost on factory, and the headroom came
  from raising the bounds - the far max (16) now exceeds 9.6's own 12 ms, the remote max (24) is twice it.
* Evidence: same load (2.7), same suite: branch far 4.79 / 8.60 ms (mean / max), remote 9.78 / 10.25; factory far
  4.68 / 6.28 (`runs/econz-v/logs/074244_389_*` vs `080011_6745_*`). The trunk's failing run was 4.89 / 8.82.
* Fix: keep the far max at 9.6's 12 ms (and a mean guard), recover the cost (profile the window's per-event recounts and
  the turns), or have the coordinator accept the bound change as a deviation.

### 5. [minor] The window's own record I/O is outside background.io's per-beat cap and grows with the beat
* File: `sentient/hollow/economy.py` `_Window.let_go` / `release_one` (power_fail -> release_record), `_dark_pass`
  (put_at -> put_record, release_record) - direct record writes from the background (ECONOMY 9.3: at most 4 loads and
  4 writes a hive a beat through the queue).
* Evidence: `verify/p4_io.py` (small hive, every deck in RELEASE): worst beat (12, 12) loads/writes at 20 s and 120 s
  beats on the branch, (6, 6) at 1 s; factory at most (3, 3) / (4, 4). Not in report.md; B3's whole-beat XFAIL names
  only WP-21 and WP-22.
* Fix: document it and route it (WP-22 / Z3), or let the window's releases and moves go through `background.io` with
  their clock times.

### 6. [minor] One-day steps diverge from 20 / 120 s beats while the docstrings claim the same decisions at the same clock times
* Files: `sentient/hollow/economy.py` `_Window` docstring and module docstring, `sentient/hollow/background.py` EVERY
  comment, doc_delta 1b ("at ECONOMY 9.1's cadences and in one-day steps").
* Evidence: `verify/p6_d6_steps.py` (D6's 3-day hive, Cantor held): at 20 s and 120 s beats every dark/lit event at the
  same clock time (deck 1 dark at 56.64 gh, 61.67, 68.67; deck 2 at 60.33, 67.33); in one-day steps deck 1 goes dark
  first at 65.02 gh, 3 dark episodes instead of 5, deck 3's bank 0.584 against 0.393 at the end (the same places at the
  end). `p6b_turnsmax.py` with TURNS_MAX 60 and SUB_MAX 60: still 61.69 gh - the turns every 100 s, the device steps and
  the once-a-beat satisfaction, multipliers and lines all contribute.
* Fix: correct the claims (one-day steps keep the care rules - D6 - but approximate the power timeline), or take the
  stepped devices' turns at 20 s in long steps and read sat/mx/lines at the window's events.

### 7. [minor] Outside a scope ECO.put / cap_of are still O(N) a call
* File: `sentient/hollow/economy.py` `_kept` (`same()` walks every device at every read outside a scope).
* Evidence: `verify/p5_put_cost.py`: outside a scope put 6.3 / 13.5 / 22.4 / 35.4 / 73.9 us at 31 / 101 / 238 / 401 /
  601 devices (factory 14.7 / 40 / 96 / 154 / 223); inside a scope 2.7-4.7 us flat; made() now O(1). The world's ticks,
  the panels' loot and logistics call put outside any beat.
* Fix: a device-set generation counter bumped by Devices.make/remove/record replacement (then `same()` only when it
  moved), or hold `economy.scope` over the world's device tick round.

### 8. [minor] economy._TABS keeps every dropped hive alive (up to 64)
* File: `sentient/hollow/economy.py` `_TABS` (strong `(hive, _Tab)` entries; nothing calls `invalidate(forget=True)` or
  clears it when a world is unloaded).
* Evidence: `verify/p9_tabs_retain.py`: 8 large stand-in hives built, settled and dropped - 8.9 MB still allocated with
  8 hives in `_TABS`, 2.0 MB once cleared (factory 2.0 MB). Bounded (~55 MB at 64 large hives), but every world reload
  leaks its hives until 64 newer ones push them out.
* Fix: clear `_TABS` on world load/unload (or key it on the devices dict with a weak reference) and add a check.

## Checked and fine
* 12 commits read (30be72f .. 8551129 and the resume merge); every one signed (`gpgsig`) and ending with the two
  attribution lines; owncheck `--base 380301b --head HEAD` CLEAN (6 files); no .pyc; the branch contains the factory tip.
* `background.EVERY == EVERY_DESIGN` (remote 120 s), `CANTOR_AT` remote 120; the WP-05/closer XFAILs are checks (EQ
  along the day at 120 s: stocks worst 0.12 of tolerance, staffing 0; B-EQ 3 days at 120 s: 0.09 / 0.00, the same
  places; D6 past the reserve at 20 s, 120 s, one-day: 0.00 gh unfed, dry at 6.3 gh at every size); B3 stays XFAIL with
  WP-21/WP-22 named. Deviations in the suite (remote end-of-day REMOTE_ABS, D6 held >= 5, Staffing) are documented and
  reproduce at 20 s too (`p6`: 8 held / 22 penned at 20 s, 120 s and one-day steps alike).
* (b), (d): RELEASE every clock second (E2), FAILED's care kinds at the cells' dry time, DARK_GRACE_H and TRUNK_BACK_H as
  window events - identical event times at 20 s and 120 s in a 3-day hive (`p6`).
* (e): the scope - within a scope the device set (dict, size, rows' generation) is checked at every read, broken flags
  and occupancy live, the caps keyed by the broken flags, `invalidate` after growth, the kept table checked whole at a
  scope's first read; no staleness path found in today's beat (only growth adds/replaces devices and it is followed by
  invalidate). Settle alone 0.92 ms on the 267-device stand-in (9.6: 0.4; WP-17: 1.8-2.9); far beat linear 0.16 ->
  3.55 ms over 1-300 devices - the builder's numbers reproduce.
* (f): `levels_msg` carries `belt` (logistics.belt_speed, steps of 0.05); `needs()` counts the pipeline without counting
  trays twice.
* v1 unchanged: test_hive_v1_pin 34 digests; beat2 / ready / settle refuse a v1 hive; the cursor's v1 path untouched;
  test_hollow.py ALL OK.
* Content boundaries: the new strings are logs ("The power failed on deck %d of %s.", "... browned out: %s let its people
  go.", "... has power again"); no sexual or reproductive vocabulary, no model names; nobody dead in any probe or suite.

## Tests (through hrun econz-v)
* light: test_hollow_background (rc 0, ALL OK, 14 s, 1 XFAIL B3; B6 near 1.75/4.16, far 4.79/8.60, remote 9.78/10.25
  ms), test_hollow_economy (rc 0, 2 s), test_hollow_econz (rc 0, 1 s), hivetwin --self-test (rc 0), test_hollow_logistics
  (rc 0), test_hollow_safety --unit (rc 0), test_hive_v1_pin (rc 0), test_hollow_cantor2 (rc 0), tools/hollow_economy.py
  --size small --doctrine labor --days 1 --out out/econz-v/eco (rc 0, 10 checks, H2 short as before); also
  test_hollow_words, test_hollow_registry, test_hollow_lines, test_hollow_panel --unit, test_hollow_panel_math (rc 0).
* heavy: test_hollow.py (rc 0, ALL OK in 150 s, no Hollow errors), test_hollow_creative.py (rc 0, all checks, 44 s).
* factory (for comparison): test_hollow_background (rc 0, B6 far 4.68/6.28).

## Notes (not findings)
* `ready()` lands the beat's moves before the window, working both places with the beat-start ledger; a band change
  earlier in the same beat is not seen by that work (the builder's documented release residue is one case of it).
* The window runs the dark decks' pass at every event after a deck's grace; cheap in every probe here.
