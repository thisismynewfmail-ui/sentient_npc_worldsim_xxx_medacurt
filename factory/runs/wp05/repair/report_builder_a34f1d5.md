# WP-05 Economy core, the v2 beat, the stand-in hive, the twin harness - builder's report

Branch `fp/wp05` (worktree `.claude/worktrees/fp-wp05`), base `factory` @ `5444a31` (unchanged during the build).
Python always `PYTHONDONTWRITEBYTECODE=1 python3 -B`; suites through `hrun wp05 light ...`; every output under
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp05/`. Worktree clean, no `.pyc` touched.

## Commits (all signed, all with the attribution lines; checked with `git cat-file -p` and `git log`)

| sha | subject |
|---|---|
| e48bf7a | Hollow economy: the factory's ledger (WP-05 first step) |
| ce04094 | Hollow v2 beat: beat2.run in the design's order, the stubs its later owners fill, a plan meta fixture |
| ce9999f | tests/hollowstand.py: the stand-in Hollow and a v2 hive from a plan meta |
| 337695d | tests/hivetwin.py: the twin-hive harness that sees indirect harm |
| 21911c6 | tests/test_hollow_economy.py: the ledger's acceptance suite; the economy's fixes it found |
| 624fbb6 | tools/hollow_economy.py: the balance harness's skeleton |
| ec3a504 | Hollow economy: a settle computes its device list, caps and perfusion once |
| b95040d | Hollow economy: resume() clears a stop or a jam; the suite checks the v2 beat's order |
| 0ef41f1 | test_hollow_economy.py: care's draw past the pile's cap; a non-care lumen eater at the reserve |
| 19f3aef | economy.py, beat2.py: lines wrapped to 120 columns |
| 8f5b20c | Hollow economy: a dark deck's powered holders let go on every dark beat |
| 51c1da6 | economy.py: its docstring names every rule that is its own (the trunk, the dark beat, the v1 adapter) |
| d88bfda | test_hollow_economy.py: E10's non-kind producers in the audit's words (the pockets the Maw searched) |
| a34f1d5 | Hollow economy: a saved ledger made sane; loot never past the verb's count; study and learn |

## Files (all new; `owncheck.py` CLEAN, 11 files, against `allow.txt`)

| file | lines | what |
|---|---|---|
| `sentient/hollow/economy.py` | ~2100 | the ledger: `init_eco`/`ensure` (ECONOMY 1.3), `settle` (2.4.1) with `power_settle` (2.5, five bands per deck, care first, the battery, the black start, the wheel's climb, the trunk), `lines_settle` (2.2, 2.6), `stocks_settle` (2.10), multipliers (2.7), the API of 2.9 (`level power_at band rate put draw view needs mult deck_index` + `made draw_line`), `levels_msg` (P-2), `sabotage`/`take_loot` on 3.9's grammar without any alarm (F-5), the lumen care reserve and the dark deck's moves (D3), attribution tags, `tagged`, fallback flags and `care_critical` (F1(1)), `resume`, `mend`, `black_start`, `locked_out` |
| `sentient/hollow/beat2.py` | ~150 | `run(H, hive, dtc, now)` in 2.4's order, each step guarded; `reach`, `drift_and_escapes` (v1's step 8 for v2 hives), `near` |
| `sentient/hollow/growth.py`, `background.py`, `ambient.py`, `social.py` | stubs | `step`; `tier`, `cursor` (works every device every beat), `moves`; `update`; `bg` - called through module functions only, so WP-16/17/24 replace them without touching the beat |
| `tests/hollowstand.py` | ~470 | the stand-in Hollow grown from `test_hollow_safety.py`'s: no world, real `Devices`, real `Logistics` (hoard, no chunks), `make_npc` women, a v2 hive from the plan meta (`deck`/`hall` per device, pens, `init_eco`), `v1_hive`, `device`, `woman`, `hold_in`/`hold_out`, `fill`, `standin_kind`/`forget_kind` (restores what it replaced), `run`, `clone` |
| `tests/hivetwin.py` | ~300 | `twin`, `harm`, `window`, `compare`, `check`; `--self-test` |
| `tests/test_hollow_economy.py` | ~1300 | the acceptance suite (below) |
| `tools/hollow_economy.py` | ~280 | the harness skeleton (ECONOMY 10.1) |
| `tests/data/plan_meta_small.json` | 27 KB | factory-gen `acfa351`'s `build_hive2(7, "labor", "small", blocks=False)` meta, trimmed to what the stand-in and the economy read (generated in scratch by `out/wp05/gen/gen_meta.py` + `trim_meta.py`, read, then copied in) |

## Acceptance (through hrun; logs in `runs/wp05/logs/`)

| command | rc | result |
|---|---|---|
| `hrun wp05 light 60 tests/test_hollow_economy.py` | 0 | ALL OK, 95 checks, 1.3-1.5 s (< 3 s, checked by the suite itself) |
| `hrun wp05 light 120 tests/hivetwin.py --self-test` | 0 | ALL OK, 7 checks, ~1.0 s |
| `hrun wp05 light 120 tools/hollow_economy.py --size small --doctrine labor --days 1 --out .../out/wp05/eco` | 0 | 24 beats in 0.35 s; `eco_small_labor_3_steady.json` + `.csv` written in scratch |
| `tools/hollow_economy.py ... --out ./x_out` (inside the repo) | 2 | refused, nothing written |
| `tools/hollow_economy.py --size large ...` | 2 | refused with the reason (only the fixture until hive_gen2 is on the trunk) |
| regression: `test_hollow_words.py` (scans the 6 new modules: 56 server files), `test_hollow_registry.py`, `test_hollow_panel_math.py` | 0 | ALL OK |

`test_hollow_economy.py` sections and what each proves:
* **E1** closed form: a steady ledger (a deficit the battery covers then the banks carry, stores, lines, the cisterns,
  production by the settle's v1 adapter) - one 1200 s settle = 1200 x 1 s = 20 x 60 s for every stock, the battery,
  the cisterns, the stored lines and the three banks within 1 %; banks crossing FULL into DIM end in the same band at
  every step size.
* **E2** DIM's factor P / 0.6 (care at 1); SHED idles shed <= 2 and drops their draw from the deck's need; the doctrine's
  WANTS kinds one band higher; RELEASE one device a beat, lowest shed first (memory, maw, frame), care holding, other
  decks untouched; FAILED on that deck only (powered holders let go, the cradle kept on the reserve), a woman put in
  meanwhile let go at the next beat, the bank pinned under 0.05; the black start refused on 0.6 charge, on 1.0 the bank
  at 0.2; the wheel's walkers lift a dark deck 3, deck 1 lights again an hour after through the trunk; care_first's
  three regimes (proportional, capped, short of care).
* **E3** discharge = the deficit, cells spent = dis x h / CELL_E exactly with the fraction in `lumen_f` (v1's int kept);
  the cap 0.10 (+0.05 a String) on the non-care part, care's part besides; care past the cap fed in full (30 pods,
  0.3 pu); a non-care deficit stops at the care reserve; a non-care lumen eater (the skin vat) gets nothing at the
  reserve; recharge only with a String (surplus x 0.6 / 0.05); the same cells spent at every step size.
* **E4** two consumers share a short stock in proportion, care first and in full, the debt booked, paid first from
  production, need 1.0 while it stands; `rate()` = sat x power factor x multiplier; `draw()` outside the settle.
* **E5** heat made by climbers and a fever, delivered by the flow, shared by need; an empty heart cools the halls; the
  comfort lamps' draw counted as care when cold, none when warm.
* **E6** sap (rowers less leak and rams; +0.02 at alarm; a door cycle as an event), pneuma (a trip), charge (a Spark
  woman's 0.125 less the leak; nothing under torque 0.3, the leak alone), the cisterns (processes served in order
  down to the reserve, the vines dry first; dry cisterns: every process stops, drinking a debt), the fallback flags
  (water, wheel, trays, walk, crank).
* **E7** the multiplier product clamped 1.4 / 0.6.
* **E9** stop, jam, break (refused occupied), `line_zero` (held, emptied, `@dev` until mended), `nerve_zero:@deck`,
  `stock_spoil` (n, tray, all, session, flask), every `stale:` what, `lockout`, `false_sum`, `freeze:census`,
  `shift_cut`, `-`, `(step)`, unknown and loot keys refused; `take:` from the bank, a tray, every ready vial, the whole
  tray, the hoard by identity, her own crown; `resume()` undoes a jam; every tag with until/by/dev/eff/t; tags expire
  (those whose device is still stopped or whose stock is not back last); **no alarm raised** (on_alarm patched: 0 calls).
* **E10** no dead ends over integration 2.3's 47-kind table (embedded fixture; the registry once all 33 rows exist):
  every key a resource of 3.6; every resource a tier-A kind uses made by a tier-A kind or the hive's own hands, every
  one it makes used; B/C kinds closed within a large hive; nothing a tier-A kind needs made only by B/C kinds without a
  fallback; the old dead ends have sinks; the live registry's makes and eats all in the table.
* **E11** `manager._hive_beat` (or `_hive_beat_v1` once WP-30 splits it) on a stand-in v1 hive = the recording made at
  `5444a31`, field for field, over 8 beats (power, lumen, reach, alarm, the calls in order with their dtc and near;
  drift, an escape, a power failure and its releases); `beat2.run` and `settle` refuse a v1 hive and change nothing;
  the API reads a v1 hive as v1 does.
* **the v2 beat**: `beat2.run` calls settle > dark_moves > reach > cursor > growth > advance > bg_hive > moves > decide
  > ambient > social > gallery > drift (recorded); a game day on the plan's hive without an error; junk dtc; v1 refused.
* **D3** the reserve = 6 gh x the care load as if cold; every deck dark 6 gh with nothing generating: the frame let go,
  cradles, berth and the spring-held ward kept, care fed 1.000 throughout; the reserve spent: powered care kinds let go,
  the ward holds; a dark deck's women (two in a berth, one set down loose) in the lit decks' wards after 15 clock s,
  the one in the world given a prio-3 "dark" order; lumen loot refused at and half a cell above the reserve, then only
  what lies over it; gel above its reserve only; salt never under a care debt.
* **F1** an own water drought is care-critical, the same drought tagged is not (its fallback flag says so, by "p");
  the tag ends with its window and the drought is the hive's own again; a dark deck likewise (black start the fallback
  both ways, flagged once tagged); a stopped heart and an old care debt likewise.
* **the record**: every v2 key (1.3), kept on a second `init_eco`; P-2's message (every field, 0.05 steps); F-7 (the Maw
  on deck 0 reads deck 1; junk decks read deck 1); `needs()` all 0..1; the record is plain JSON; a saved ledger with
  NaN and Infinity in it is made sane on the next beat; the hive's own counters (faces) stay its v1 keys under
  put/draw, knowledge goes to study (`study`/`learn`), a stray key banks nothing.

`hivetwin.py --self-test` (seed 5, 6-gh windows): an unlevered twin = its base (0 differences); 24 captives alive; a
dial doubling a stand-in drawer is caught (plasma and blood, end and worst); a power cut the v1 Cantor answers by
putting a rested woman on the wheel is caught (held, planned hours, hours held); a cosmetic colour and a reading of the
ledger are not caught; no error in any run.

## Mutations (plan 4.2; `runs/wp05/mutate.py`, `runs/wp05/mutations.txt`)

Each run in a scratch copy of the tree with one guard removed; the suite must go red: M1 lumen loot ignores the reserve
(1 FAIL), M2 the discharge ignores it (3), M3 non-care lumen rationing ignores it (1), M4 a dark deck lets its care
kinds go (4), M5 no dark moves (1), M6 care_critical ignores the tag (1), M7 sabotage writes no tags (5), M8 sabotage
raises an alarm (2), M9 care held to the pile's rate cap (1). 9 of 9 caught (M3 and M9 were not at first: the two
tests that pin them were added, 0ef41f1).

## Numbers

* settle on a 237-device stand-in hive with 93 held: 1.76 ms mean (5.87 ms before the settle-scoped cache, ec3a504).
* a game day (24 beats) of the full v2 beat on the plan's small hive with 18-20 women: ~0.09-0.35 s.
* harness scenarios (2 days, dt 20): steady, blackout:3 (deck 3 dark 5 gh, the wheel's walkers lift it), a dynamo jam
  (decks 1-2 fall to DIM: the dynamo is the only generator a v1-kind hive has), decline, surge, no_heart and a non-live
  sabotage (both run as steady with a note) - all rc 0, 0 errors.

## Pictures read

None: a server and test package (no browser part).

## Deviations from the plan and the design (each with its reason)

1. **Instantaneous lines smoothed by `1 - exp(-dtc / tau)`**, not `min(1, dtc / tau)`: the closed form the design asks of
   the settle (E1, H13); the two agree to first order for dtc << tau.
2. **A line no built device makes holds its founding value (LINE0)** and needs nothing: kinds come online by waves
   (plan 0.4); without this every v2 hive before D1 would read droughts nobody can staff. `nerve` 1.0 where no relay is
   built is the design's own case of this rule. A debt still reads as need 1.0 made here or not.
3. **The stored lines sap, pneuma, charge and brine are used by events** (`draw_line`), not per game hour: R2 names
   their per-kind uses per event ("a grille lift", "a trip", "a restart"); water's per-hour uses are drawn every beat.
4. **The care reserve is sized as if the halls were cold** (the comfort lamps on) and **care's draw on the cells is not
   held to the pile's rate cap**: "care never fails" (2.10) and D3 ("only care may draw on it") over the pile's physics.
5. **FAILED**: powered holders let go (v1 semantics per deck) - on every dark beat, not only the first; the care kinds
   stay while the reserve feeds them (D3); kinds that make power (shed None) never let go (the wheel's own climb needs
   its walkers). **The trunk runs through deck 3**: while deck 3 is dark the lit decks run on the battery alone; decks
   1 and 2 light again after a black start or once deck 3 has stood lit 1 gh and they have been dark 1 gh (2.5's "then
   need the trunk").
6. **The surplus charges both the banks (surplus / 3) and, with a String, the cells (x 0.6)** as 2.5's pseudo-code does
   (it was tuned that way); noted for Z1.
7. **Comfort vs growth heat from the row**: a kind with `heat > 0` and `heat` not in its `mult` is a comfort kind (its
   floor lamps draw `heat` pu a held woman when the hall is under 0.7); a kind whose `mult` names heat is a growth
   consumer. This matches 2.6's lists for every row R2 writes.
8. **RELEASE's order within a band**: the earliest session end (`ah.end_t`, once WP-21 sets it), then the latest put,
   then the id (2.5.2's "nearest their own exit, then the newest occupant").
9. **v1 kinds in a v2 hive**: `V1_ADAPT` puts the vine's gel and the cradle's resin (the makes no v1 code makes,
   kindspec.field's own list) until the kind's module declares `eco_puts`; `V1_ACTIVE` says when a v1 fixture works
   (the skin vat while a face grows, a rest niche while `st.who` is set, the dais never); the dynamo's walkers by v1's
   `st.spin` rule. The v1 kinds still read `hive["power"]` (the mean of the banks) until WP-21.
10. **E11 isolates the v1 beat's own arithmetic and order**: the device work, the missions, the minds, the Cantor and
   the gallery are recorded calls (with their dtc and near); drift, escapes and power_fail are real. Device behaviour is
   pinned by the device suites, so a later legitimate device change does not break E11, while any change to the beat
   does.
11. **E10's design table is embedded in the test** (no extra data file in the package's list), with the non-kind
   producers (the Wrights' crown and brine chores, raids, the pockets the Maw searched, the hoard) and readers (the units, castes, Cantor,
   missions) 2.2/2.3/2.12 name; `tone` is not in the drover's makes (her tone is a med field, not a resource of 3.6).
12. **Tag grammar**: `line:<k>`, `deck:<d>`, `stock:<r>` as specified; a `stale:` effect tags `stock:<the knowledge
   key>`; every effect also tags its device's deck. Windows: stop/jam/break while the device stays down + 0.5 gh;
   line holds h + 0.5 gh (h = 0: 1.5 gh); spoils a day or until the stock is back; lockout and freeze their hours.
13. **`stale:reading`, `stale:voice`, `stale:face` mark the device's `proc.stale`** and never undo a reading or a kept
   voice: undoing them would bring her back for a second session (audit F2/F4's spirit).
14. **`take_loot`'s tray keys** for items without a resource of their own: bands `census`, reels `mimic`, spools `hands`,
   reeds `voices`, splints `medicine` - D-wave kinds use these keys in `dev["tray"]` (or the panel passes `n`).
15. **Added to the API**: `resume(dev)` (every restart/unjam path clears a stop or jam with it), `made()`, `draw_line()`,
   `black_start()`, `dark_moves()`, `mend()`, `locked_out()`, `fallbacks()`, `care_critical()`, `tag()`/`tagged()`,
   `reserve_of()`, `care_reserve()`. Fallback flags are published (`eco["fb"]`: name -> `{tag, by, decks}`); the economy
   applies only the comfort lamps itself - the rest are the castes' chores (WP-23).
16. **`dark_moves`**: wards = `recovery_for(None, 2)` + `store_kinds(2)`; a woman held in a recovery kind or failing
   goes only to recovery; with no ward free only the loose and penned go to a lit deck's pen - a held woman keeps her
   reserve-fed place until a ward frees.
17. **The harness skeleton refuses sizes and doctrines other than the fixture's** until hive_gen2 is on the trunk (it
   uses build_hive2 automatically once it is); its checks are the short forms a v1-kind hive can show.
18. **hivetwin's planned held hours** use each place's session cap (`cap_h`, else a kind default) and exposure is the
   hours in `distressing` kinds - the session clock (`end_t`, WP-21) and `Kind.exposure` (WP-21) can replace both.
19. **No flow without a heart built**: 0.7 (full delivery) until the Inmost Heart is live.
20. **Attribution tags are written in creative mode too**: they raise nothing and only ever make the hive gentler
   (normal gates, fallbacks first) - the alarm and the panel's sabotage record (`dev["sab"]`, CONTROLS 3.9) are what
   creative mode keeps silent (F-6), and neither is this module's.
21. **Hardening beyond the design**: `ensure()` makes a saved ledger's numbers finite and in range (json reads NaN and
   Infinity back); `take_loot(..., n)` never exceeds the count its key names; `put`/`draw` keep the v1 counters
   (`faces`, `money`, `reach`) on the hive record and send knowledge to `study` (`learn`; `study()` is 2.2's reader);
   a settle-scoped cache keeps a settle at 1.8 ms on a 237-device hive.

## Notes for the verifier

* Reproduce: `hrun wp05 light 60 tests/test_hollow_economy.py`, `hrun wp05 light 120 tests/hivetwin.py --self-test`,
  `hrun wp05 light 120 tools/hollow_economy.py --size small --doctrine labor --days 1 --out <scratch>`; mutations:
  `PYTHONDONTWRITEBYTECODE=1 python3 -B runs/wp05/mutate.py <worktree> <scratch dir>`.
* E1's steady ledger keeps every stock ample on purpose: rationing a short stock is a one-beat lag by design (2.4.1),
  exact only for steady flows.
* `standin_kind` writes into `kindspec.SPECS` and `devices.KINDS` in the test process only and puts back what it
  replaced; stand-in keys are `sx_*` (and `galvanic` for the String count, restored after).
* beat2 is not wired into the game (WP-30); no existing module was changed.

## Notes for the coordinator (interfaces the later packages take up)

* **WP-15** `logistics.put` puts into the tray, then `economy.put` for the bank; the Vault Hall's lumen must respect
  `care_reserve()` like `take_loot` does (the D3 gate).
* **WP-16** `growth.step` (the stub); the dark deck's moves are already `economy.dark_moves` (called by beat2).
* **WP-17** `background.tier/cursor/moves` (stubs; the cursor works every device every beat).
* **WP-21** call `ECO.resume(dev)` from the v1 kinds' restart/unjam hooks (the v1 dynamo's unjam clears only `st.jam`);
  move v1 kinds from `hive["power"]` to `ECO.power_at/rate`; I-CARE through `hivetwin.check(H, hid, lever, secs)`, with
  `end_t` for planned hours.
* **WP-22** read `care_critical()`, `fallbacks()`, `tagged()`, `needs()`; `eco["stale_alloc"]`,
  `eco["missions_v2"]["false_sum"]`, `eco["shift"]["cut"]`; avoid dark decks as destinations (today's Cantor does not
  know decks: beat2's dark beat lets anyone put there go again).
* **WP-23** act on `eco["fb"]`; `black_start()` for the spark chore; chores call `resume()`/`mend()`.
* **WP-24** `ambient.update`, `social.bg` (stubs).
* **WP-29** completes `tools/hollow_economy.py` (H3, H4, H8-H10, H13, the matrix, live-subset mode).
* **WP-30** `_hive_beat` dispatches gen 2 to `beat2.run`; `_found` v2 calls `economy.init_eco(hive, plan)`; sends
  `economy.levels_msg(hive)`; `Devices.make` should copy the spec's `deck` and `hall` (the stand-in sets them after
  `make`).
* **WP-31** once all 33 rows exist, E10 reads the registry instead of its fixture (automatic).
