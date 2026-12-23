# WP-15 Logistics v2 (ECON, I-C) - builder's report (with the repair round on top)

## Repair round (after the verifier's FAIL, Dec 19) - STATUS: REPAIRED (all 7 findings fixed; acceptance green)

Repair agent on `fp/wp15` (from 604632a).  Commits (both signed, both ending with the two attribution lines):
`d9e9d1f` (the seven findings + their checks), `4390672` (a take and a shut chest within one tick; junk stones' keys).
Files: `sentient/hollow/logistics.py`, `tests/test_hollow_logistics.py` only (owncheck CLEAN, 2 files).  Scratch:
`runs/wp15/repair/` (mutate2.py, sections.py, probe_gift_twice.py), `out/wp15/` (base604, basef66, merged,
before_after copies).

### First: the post-pause reruns on 604632a (the coordinator's binding note)

Run on a `git archive 604632a` copy (out/wp15/base604) so the worktree could be edited meanwhile: test_hollow.py rc 0
ALL OK in 144 s (log 031326_26315_test_hollow.log); test_hollow_creative.py rc 0, all checks passed (35 s; log
032214_30886).  (The verifier's own reruns on 604632a: both rc 0.)

### The findings: confirmed, fixed at the root, proved

| # | finding | confirmed? (evidence on 604632a) | fix | proof (fails before, passes after) |
|---|---|---|---|---|
| 1 | BOUNDARY D3: a vault take loots the lumen care reserve | YES - verify/probe_d3_full.py: reserve 7.20, 32 cells shown, chest open, care draws to 6.70, all taken -> battery 0.00; probe_d3.py: 3.00 and (not open, inside the 5-s window) 0.50 cell of the reserve | `_debit` takes only what a non-care hand may (economy.draw non-care: above the reserve, nothing in a care debt) - the care=True fallback is gone; what a take racing a draw within a tick could not debit is counted in `eco["stats"]["looted_short"]`.  Plus the stale-offer fix (2): the mirror runs at once when a shown stock falls, and the open chest is written over when it offers more than is free (its window sent again) | new checks "D3, a take racing care's draw within a tick" (battery stays 6.70; 32 counted short) and "care draws the battery under its reserve while chest 1 is open: at the next tick the open chest shows no cell and its window is sent again"; both FAIL on 604632a's code (battery 0.00; chest not written), pass now.  Probes now: probe_d3_full 6.70 -> 6.70; probe_d3 0.00 cells from the reserve in all three cases.  Mutations R1 (the care fallback back), R2, R3, R5 red |
| 2 | BUG: the stale offer duplicates goods | YES - probe_mirror P-C: 10 plates shown in the open chest, the hive draws 9, all 10 taken -> debited 1, 9 made from nothing.  Also found by the repair: a gift is shown twice (left in the chest it was put into AND written into the hoard's chest the same pass) - both taken, one booked (repair/probe_gift_twice.py: "DUPLICATED") | Every pass now writes over any chest that offers more of something than its share now - the open one too (`_show_open`: interact's own container message to each client) - and the mirror runs at once (not at the next 5-s pass) when a stock a chest shows falls or goes into a care debt (`_mark`/`_dropped`), when the hoard changes (dirty, as before) or when the open chest (or the one shut since the last tick) was changed (`_open_changed`: the take booked before the hive can draw on goods the player already holds) | new checks: "chest 1 open with 10 plates, the hive uses 9: at the next tick the open chest shows the 1 left (its window sent again); the player takes it - debited 1, nothing made from nothing"; "a stock that rose waits ... one that fell is written at the next tick"; "a necklace put into chest 3 ... shown once"; "three plates taken and the chest shut within a tick: booked at the next tick" - the first four FAIL on 604632a's code.  probe_gift_twice now "ok".  Mutations R2, R3, R4, R13 red.  NOTE: the verifier's P-C itself still prints "9 made from nothing": it takes in the same tick as the draw (no step between) - the one-tick race left, counted (looted_short 9), never from a reserve |
| 3 | MINOR: test gaps (8 of the verifier's 18 mutations pass) | YES - rerun of vmutate.py's list: V1, V8, V11, V13, V14, V15, V17, V18 not caught | one check each: two same-key rings, the player takes b's -> the hoard keeps a's (V1); the router banks shown bread, the take in that tick debits the food (V8); a potion that heals and poisons is no medicine (V11, a temporary item def); plates lying in the hoard taken from its chest come out of the hoard (V13); a kept ring spends the router's call (V14); far away, stocks and hoard changed, 0 writes (V15); a care debt on gems hides the stones and take gives none (V17); a take from the open chest booked at the next pass (V18) | repair/mutate2.py: all 50 mutations red - the builder's 19 (M13/M17/M19 patterns moved to the repaired code), the verifier's 18 (V7 moved), the repair's 13 (R1-R13); each V* caught by its new check (log 033534_4680_mutate2.log; a run capped at 2 GB of memory, see notes) |
| 4 | MINOR: junk saves hang (gems_q, hoard_add) | YES - probe_junk: gems_q ruby 1e7 2.1 s, 1e300 hangs; hoard_add of 1e9 ropes hangs (the mutation of it grew to 13.6 GB before the kernel stopped it) | `_clean` keeps only stones the game has, each <= UNITS_MAX; `_mix` cuts the mix in closed form (`_level`: the old one-at-a-time rule exactly - equal on 20000 random mixes, out/wp15/repair/level_eq.py); `_mix_add` clamped; `hoard_add` clamps n to min(UNITS_MAX, Q_MAX x stack) (never more than Q_MAX stacks of one item) | probe_junk now: every case 0.000 s (hoard_add 1e9 -> 25600 = 400 stacks).  New checks: every stone at 1e300 with no gems left (cut to nothing at once, junk keys dropped); ruby 1e7 / 1e300 cut to the stock; hoard_add 1e9 -> 400 stacks.  Mutations R11 (hoard_add unbounded), R12 (the loop back) red |
| 5 | MINOR: a person's gem banked as a product | YES - klass({k: gem_ruby, owner: w3, from: strip}) == "product" on 604632a | `product()`: a stone with an `owner` or a `from` is not the hive's product -> klass "bait", kept by identity (2.8 lists gems with the valuables the hoard keeps as bait; O-4); an untagged stone stays the hive's product (frames, cocoons, store() of a v1 kind's delivery) | the router check now: the raid's ruby (owner t9) stays as bait beside the ring, stock_items(bait) 2; new check "a stone taken from a person ... bait; an untagged one is the hive's own product" - FAILs on 604632a.  Mutation R6 red.  Deviation 7 amended |
| 6 | MINOR: 200 capsules + 200 fx in one beat | YES - P-G: 3000 plates waiting, pneuma 1.0 -> 200 crates and 200 hollow_capsule fx at once | `_post`: one goods capsule in a deck's tube at a time - the next leaves its station when the last is up (TRIP_S), never before the goods were seen waiting (`gwait`) or before the beat began; up to CAPSULE_CRATES 4 crates a capsule (0.004 pneuma a crate, as before); one fx a capsule, only while it still rides (`dur` = the rest of its ride); closed form over long beats (a capsule a ride; at most 200 crates a beat's catch-up).  State `post`/`gwait` saved and made sane | P-G now: 1 capsule (4 crates), 1 fx.  New checks: "3000 plates wait at deck 2's gullet: one goods capsule ... the next only when it is up 8 s later"; "out of sight a 90 s beat sends a capsule a ride (11 capsules)"; "a game day's catch-up ... at most 200 crates (50 capsules)" - FAIL on 604632a.  Mutations R7, R8, M19 red |
| 7 | MINOR: gen-2 step x3.6 the base | YES - probe_steptime: gen-2 0.604 ms (604632a) vs 0.166 ms (f66bdc4) | `_geom`: the sweeps, the box round them, the Vault Hall's middle and the vault cells worked out once a hive (static plan data; again only when the plan lists or the place change); `_gather`: the line items found in one pass over the item entities, a box test first, no sort (the v1 single 60 m sweep keeps ents.near) | probe_steptime now: gen-2 0.047 ms a step (x3.5 faster than the base, x13 than 604632a), v1 0.166-0.188 ms (base 0.168-0.174).  New check: sweeps worked out once in 40 ticks, 0 ents.near calls, the same 46 items the sweeps find.  Mutations R9, R10 red |

### What changed in the builder's deviations (see the list below, marked "repair")

2 kept (lumen cells in chest 1: v1's loom parts are cells, plates and silk) and made airtight by 1 and 2; 7 amended
(CAPSULE_CRATES 4, one capsule in the tube; a person's stone is bait); 10 amended (the open chest is written when it
offers more than the hive holds, its window sent again); 12 replaced (never under a reserve; the one-tick race counted).

### Acceptance and the suites (hrun; logs in runs/wp15/logs/)

| command | result |
|---|---|
| `hrun wp15 light 120 tests/test_hollow_logistics.py` (4390672) | rc 0, ALL OK, 109 checks, 0.4 s (< 3 s; log 034208_8738_test_hollow_logistics.log) |
| `hrun wp15 heavy 1500 tests/test_hollow.py` (4390672) | rc 0, ALL OK in 128 s (105 checks; log 033650_5673) |
| `hrun wp15 heavy 900 tests/test_hollow_creative.py` (4390672) | rc 0, all checks passed (85 checks, 35 s; log 033903_7136) |
| light: test_hollow_economy, hivetwin --self-test, test_hollow_words, test_hollow_registry, test_hive_v1_pin, tools/hollow_economy.py --size small --doctrine labor --days 1 (4390672) | all rc 0 |
| the would-be merge with factory 5468239: `git merge-tree` clean (tree cdb52c2); in that tree: test_hollow_logistics, test_hollow_economy, test_hollow_background, test_hollow_words, test_hollow_registry, test_hive_v1_pin, hivetwin --self-test | all rc 0 |
| `hrun wp15 light 1800 runs/wp15/repair/mutate2.py <worktree> out/wp15/mut2` | 50 of 50 red (M1-M19, V1-V18, R1-R13) |
| the new checks against 604632a's logistics.py (repair/sections.py in out/wp15/before_after/old) | 15 FAIL (capsules 3, router/bait 4, junk 1, post 1, stale 5, sweeps 1) |
| verifier probes rerun (verify/*.py) | probe_d3_full / probe_d3: nothing from the reserve; probe_mirror: P-A, P-B, P-D right, P-G 1 capsule 1 fx, P-C the zero-tick race counted; probe_junk all 0.000 s; probe_reload unchanged (PASS); probe_steptime 0.047 ms |
| `owncheck.py --base f66bdc4 --head fp/wp15` | CLEAN (2 files) |

### Notes

* The one race left: a take landing in the same tick as a draw that leaves the chest offering more than is there (the
  manager's beat runs after the tick's logistics step; a take message can arrive before the next step).  Such a take is
  debited only from what a non-care hand may take and the rest counted in `eco["stats"]["looted_short"]`: the reserve is
  never touched, and the window is one tick (it was the whole time a chest stayed open, or 5 s for any other chest).
  Closing it fully needs the draw side to know the offer (economy.py, WP-05's file).
* The verifier's P-C probe models exactly that zero-tick race (no step between the draw and the take), so it still
  prints "9 made from nothing"; the suite's ticked version shows nothing made from nothing.
* Memory: the first run of mutate2 let R11 (hoard_add unbounded) grow to 13.6 GB before the kernel's OOM killer stopped
  that one process (dmesg: python3 pid 3957, the mutation's own run); mutate2 now caps every mutation run at 2 GB
  (RLIMIT_AS), a MemoryError counting as red.
* test_hollow_aliens.py was not rerun (not in this package's acceptance; its known reds are WP-23's/pre-existing): with
  finding 7 fixed a gen-2 hive's step is now cheaper than on the base, so the timing concern the verifier raised for the
  wave gate is gone.
* Hand-offs unchanged from the builder's list, plus: D1.6 throatway - a goods capsule now carries up to 4 crates
  (`fly[i]["crates"]`); its `goods: take the capsule's crate` can split one crate off `goods`.

Status: BUILT; light acceptance green on the final commit; the final heavy reruns are filled in below as they land.

Worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp15`, branch `fp/wp15` from `factory` at
`f66bdc4`.  Files (allow.txt): `sentient/hollow/logistics.py`, `tests/test_hollow_logistics.py` (new).  Nothing else
touched (owncheck CLEAN, 2 files).

## Read

plan.md WP-15, 0-0.4, 4, 5, 9 (D3), Appendix A/C; decisions.md; economy_minds.md 2.2, 2.8-2.12, 11 (E8), Appendix A;
integration.md 1.3 (P-2), 1.4 (F-5, F-6), 1.5, 3.5, 3.6; audit.md D3; layout.md 4.3, 13.1-13.2, 20.3; controls.md 3.8,
3.9; runs/wp02/report.md and handoff_hooks_logistics.patch; runs/wp05/report.md (deviations, hand-offs); the merged
code: economy.py, alarm.py, beat2.py, manager.py (logi wiring, _record2, _stow, strip, on_block_broken), hive2/deck1-3
(belt lines, gullets, vaults), dev_frame/dev_loom/dev_cocoon (their store/drop_on_line calls), alien_actions
(HollowDeposit at gullets), alien_mind.on_alarm, cantor._staff, sim/interact.py (a chest's inv changes in place; the open
container), sim/session.break_block (a broken container spills), sim/entities.py, items.py/inventory.py,
tests/hollowstand.py, tests/hivetwin.py.

## What was built (economy_minds.md 2.8; plan WP-15)

The v1 paths are left byte for byte (store, _into_vaults, flush, drop_on_line, the belt and gullet loop), with WP-02's
hand-off geometry (watch_r, sweeps).  A factory hive with its ledger (`economy.is_v2`) takes the v2 paths:

* **Trays**: `put(hive, res, n, dev)` - the kind's tray (its row's `tray`, TRAY_MAX by resource; a full tray spills,
  counted in `eco["stats"]["spill"]`), else the bank (`economy.put`); haem, ichor, gel by vein (never a tray).  The belts
  carry whole units to the deck's gullet within the beat while torque >= 0.3 (as items riding the belt when watched and
  a belt runs within 6 of the device); under 0.3 the trays wait (watched: for a Drone's `collect`) or empty themselves
  out of sight after TRAY_H 2 gh (a loom's 3).  A tray's knowledge keys (bands, reels, spools, reeds) never ride.
* **Belts by torque**: `belt_speed(hive)` = (0.4 + 1.0 torque) x (0.9 + 0.1 rhythm), 0 under torque 0.3; `step()` moves
  items on a v2 hive's belts at it (v1: 1.1).  Measured: a gem's ride from the frame to deck 2's gullet takes 237 ticks
  at torque 1.0 and 414 at 0.4 - the speeds' ratio, 1.75.
* **Gullets per deck**: deck 1's is in the Vault Hall (home at once); a gullet block swallows into its deck's gullet
  (`_gullet_deck` by the plan's gullets); every deck's gullet is swept too (items thrown onto deck 1's, far from any
  belt line, are swallowed - beyond the hand-off, which swept only the lines).
* **Goods capsules by pneuma** (as repaired: one capsule in a deck's tube at a time, the next leaving when the last is
  up, each with up to CAPSULE_CRATES 4 crates; one fx a capsule): while pneuma >= 0.3 crates of CRATE_N 6 units leave
  decks 2 and 3 (a long beat's catch-up at most 200 crates), 0.004 pneuma each where a Lung is built (`economy.draw_line`; with no pneuma maker the line holds its founding value,
  economy.py's rule, and the goods post rides on it without wearing it down), riding TRIP_S 8 / 14 clock s
  (`eco["logi"]["fly"]`, saved), unloaded at the Vault Hall on arrival (`arrive`: counts to their stocks, things to
  theirs or the hoard); fx `hollow_capsule` (cargo "goods") from the deck's Spine station to the Fold's within 128 m.
  Under 0.3 the crates wait; out of sight the Drones carry them by the stairs, a crate a trip, HAUL_GH 2 / 3 gh a round
  trip a Drone (closed form); watched, the castes' `haul` chore (API: `haul(hive, deck)` -> carry -> `arrive`).
* **Nothing banked before it arrives**: `pipeline(hive)` counts trays, standing belts, gullets and capsules (for the
  Cantor); a draw gets only what is home.  A frame's gem: on the belt beside it when watched (lying still on a standing
  one), else carried to the gullet or waiting on the standing belt (`line`), which empties when torque is back or, out
  of sight, after TRAY_H.  The hive's own items left on a belt nobody watches are delivered (`_sweep_up`).
* **The Vault Hall mirror** (`Logistics.mirror`, every 5 real s while the player is within 96 m of the vaults; one last
  reading-only pass when the player leaves; at once while near when hoard items leave by another hand): every chest
  read against `tile["mir"]` first - a changed chest reconciled (`_book`: what is missing debited from the stock that
  chest shows, else from the hoard by identity, else from where the router sent it; `eco["stats"]["looted"]`; the
  attribution tag `stock:<res>` / lumen also every deck and line:power / `stock:hoard`, by the player, eff
  `take:vault`; `alarm.raise_alarm(H, hive, "loot", 0.03, by=player, pos=chest)` at most once in 30 real s; a log line
  only when raised; what the player put in becomes the hive's - food to the gut, products to their stocks, the rest to
  the hoard), its record moved to what it holds and written at the next pass; then the chests still as last written
  are written with `chest_rows` (`VAULT_LAYOUT`: 0 gems by the mix + geodes flagged `geode: 1`; 1 plates, silk, lumen
  cells above the care reserve; 2 serum, ichor, haem, bloom; 3 salt, resin, designs, clotsilk; 4.. the hoard oldest
  first).  Reserves: lumen above `care_reserve` (audit D3), salt/haem/gel/water above `reserve_of`, nothing while a care
  debt stands.  (Repair:) no chest ever offers what the hive no longer holds - when a stock a chest shows falls, the
  hoard changes or the open chest was changed, the mirror runs at once and a chest offering more than its share is
  written over, the open one too (its window sent again through interact's container message); otherwise the open
  chest is not written.  A take is debited only above the reserve (looted_short counts a take racing a draw within a
  tick).  A vault broken open spilled what it showed: taken.
  Old contents with no record (a chest filled before its ledger) become the hive's goods (no alarm).
* **The hoard** (`hive["vault_q"]`): `store()` in a v2 hive feeds it (2.8: "v1 store() becomes hoard_add" - strips,
  hauls, a v1 kind's delivery); `hoard_add(hive, items, why, owner=None, frm=None)` keeps identity (owner, from), merges
  only same-identity stacks up to a stack, FIFO, 400 stacks (the oldest lost).  `hoard_route(hive, n_max, by)`: food ->
  S food, tools -> S tools, medicine (cat medical, potions that heal and do not poison) -> S medicine, coins (tag money:
  a purse's `coins`) -> hive money, the hive's own products (plates, silk, cells, stones, vials ...) -> their stocks;
  valuables stay sorted as bait, anything else stays sorted; each routed identity in `eco["stats"]["routed"]` (64).  Out
  of sight without a working Lexicon Well the Drones sort 3 a gh (closed form); the Lexicon's device calls
  `hoard_route(..., by="lexicon")`.
* **The vault-read API**: `stock_items(hive, key)`, `take(hive, key, n, why, out=None)` (stock keys: whole units above
  the reserve, never in a care debt, the commonest stones first; food/tools/medicine then the hoard's unsorted ones;
  "bait"; "hoard"; item keys: the hoard first, then the stock), `put`, `hoard_add`, `hoard_route`, `collect`,
  `gullet_put`, `haul`, `arrive`, `pipeline`, `belt_speed`, `made_here`, `chest_rows`, `Logistics.beat/mirror/reconcile`.
* State: `hive["eco"]["logi"]` (saved with the hive), made sane once a run in place (`_clean`; junk saves tested,
  absurd counts clamped to UNITS_MAX).

## Steps (commits on fp/wp15, all signed)

| commit | what |
|---|---|
| `ca5c4ed` | WP-02's hand-off hunk adopted verbatim (watch_r = max(96, r + 30); sweeps over every belt line's box + 4), checked against the merged code first (`git apply --check` clean) |
| `54ae052` | logistics v2 (trays, belts by torque, gullets, capsules, mirror/reconcile, hoard, router, API, VAULT_LAYOUT, the D3 loot gate); smoke probe `out/wp15/probe/smoke.py` |
| `11e26a9` | the E8 suite and the fixes it found (take("hoard"/"bait") reached the stock branch - "hoard" is a stock key; a junk save's non-list "q") |
| `fb8a8d3` | the mirror reads every chest before it writes any; stale chests refreshed at once; junk hoard stacks passed over |
| `48be58b`, `5b31692` | more checks (a gift shown the same pass, the stale refresh, junk hoards; a safe read) |
| `39df79b` | the goods post wears pneuma down only where a Lung is built (economy.py's founding-value rule) |
| `4524630` | a gem's whole journey from the frame to the Vault Hall's chest (the owner's rule as a check) |
| `b3c4a7b` | store() feeds the hoard (2.8) - found by `hivetwin --self-test` going red: banking a v1 loom's lumen cells straight into the battery nudged a power-cut twin's power to 0.951 over the v1 Cantor's 0.95 mark (base 0.947) |
| `975efc3` | lines wrapped (no behaviour changed) |
| `95571cc`, `604632a` | a beat sends at most 200 crates; counts in transit bounded (a junk save of 1e12 plates no longer spins) |

## Acceptance (hrun; logs under runs/wp15/logs/)

| command | result |
|---|---|
| `hrun wp15 light 120 tests/test_hollow_logistics.py` | rc 0, ALL OK, 0.4-0.6 s (< 3 s), 86 checks (L0-L8, the journey, junk saves) |
| `hrun wp15 light 900 runs/wp15/mutate.py <worktree> out/wp15/mut` | 19 of 19 mutations caught (each removes or bends one guard) |
| `hrun wp15 light 120 tests/test_hollow_economy.py` | rc 0 (the stand-in's real Logistics with the v2 paths) |
| `hrun wp15 light 300 tests/hivetwin.py --self-test` | rc 0 (red at `39df79b`, green again at `b3c4a7b`: the power-cut twin 0.947 as on f66bdc4) |
| `hrun wp15 light 300 tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/wp15/harness` | rc 0 |
| `hrun wp15 light 120 tests/test_hollow_words.py` | rc 0 (every new string scanned) |
| `hrun wp15 light 120 tests/test_hollow_registry.py` | rc 0 |
| `hrun wp15 heavy 900 tests/test_hollow.py` (at `11e26a9`) | rc 0, ALL OK in 131 s (105 checks) |
| `hrun wp15 heavy 600 tests/test_hollow_creative.py` (at `5b31692`) | rc 0, all checks passed (85 checks, 39 s) |
| final reruns on the final commit (`hrun wp15 heavy 1500 tests/test_hollow.py`, `... 900 tests/test_hollow_creative.py`) | see "Final reruns" below |
| `owncheck.py --base f66bdc4 --head fp/wp15` | CLEAN (2 files) |

Mutations (runs/wp15/mutate.py): M1 the mirror writes over a changed chest; M2 the loot alarm unthrottled; M3 stocks
ignore their reserve (the D3 gate); M4 a care debt no bar; M5 belts ignore torque; M6 capsules ignore pneuma; M7 every
gullet home at once; M8 the loot alarm past the one door (creative raises); M9 the hoard forgets identity; M10 a v1
hive's store takes the v2 path; M11 unseen hauling while watched; M12 trays never empty out of sight; M13 the open
chest written; M14 a broken vault spills nothing; M15 the router keeps no identity; M16 fluids ride trays; M17 pneuma
worn down with no Lung built; M18 a v2 store banks at once; M19 no cap on a beat's crates - every one red.

### Final reruns

* The would-be merge with the current `factory` tip (`0f9b87e`, WP-17 merged since the base): `git merge-tree` clean
  (tree `07597ba`); in that tree (`git archive` into `out/wp15/merged`, run as hrun light would - nice, timeout, `-B`):
  test_hollow_logistics rc 0, test_hollow_economy rc 0, hivetwin --self-test rc 0, test_hollow_background rc 0.
* Heavy reruns on the final commit: (filled when they land)

## Pictures read

None: a server package (no browser part).  The client draws the capsule (`hollow_capsule`) and the belts (P-2's `tq`)
as before.

## Deviations (each with its reason)

1. **The stones' mix lives in `eco["logi"]["gems_q"]` / `["geodes_q"]`**, not `S["gems_q"]`: `economy._sanitize` makes
   every value of `eco["stock"]` a float (a dict there would be zeroed at the next load, and the economy's loops over
   stocks expect numbers).  Unattributed stones (the founding stock) show as `gem_quartz`.
2. **Lumen cells are shown in chest 1** (with the parts): 2.8's VAULT_LAYOUT names no lumen, but the plan asks for
   "stocks shown as integration 3.6's items" (`lumen_cell` is one) and "the lumen loot gate shared with the economy's
   care reserve (D3)": only the cells above `care_reserve` are shown, so the Vault Hall's lumen loot is gated as
   `take_loot`'s is.  Geodes are shown as gem items flagged `geode: 1` (3.6: "gem_* (geodes large)"; no geode item).
   (Repair: kept - v1's loom parts are cells, plates and silk - and made airtight: a take is debited only above the
   reserve and a stale offer is taken back at once, so the cells shown never reach care's reserve; see the repair
   round.)
3. **The belts stand under torque 0.3** (speed 0): the speed formula's 0.4 is a running belt's; ECONOMY 2.2 and E6 say
   "< 0.3: belts stop (Drones carry trays)".
4. **The logistics beat is driven by `Logistics.step`** (a beat every clock second while watched, every 10 out of sight;
   closed form, so the cadence sets only the granularity), not by `beat2.run`: beat2.py is WP-05's and closed, and the
   manager already calls `logi.step` every tick for every hive.  Tools that drive `beat2.run` directly (the harness,
   hivetwin) should call `H.logi.beat(hive, now)` (hand-off WP-29).
5. **"Out of sight" = the player beyond the hive's watch radius** (max(96, r + 30): where goods stop riding visibly).
   The TRAY_H fallback, the Drones' stairs and the Drones' sort run only then (C3's "unseen fallback: the player far,
   the caste present"); watched, they are the castes' visible chores (WP-23), so until those exist a watched hive's
   standing trays and waiting crates wait.
6. **The goods post draws pneuma only where a built device makes it**: economy.py holds a line nobody makes at its
   founding value (kinds come online wave by wave), but an event draw still takes from it - without this every
   factory's pneuma would run down to a drought before the Choir Lung (D1) exists.
7. **Values the design leaves open**: CRATE_N 6 units a crate; (repair) CAPSULE_CRATES 4 crates a goods capsule, one
   capsule in a deck's tube at a time (a long beat's catch-up at most 200 crates); TRIP_S 8 / 14 clock s
   (inside the Throatway's 5-20); HAUL_GH 2 / 3 gh a Drone's round trip; the router counts items (5 bread = 5 of its
   budget); the classes: medicine = cat medical or a potion with a healing effect and no poison, bait = valuables, gems,
   jewelry, relics (never a hive item), money = items tagged money (a purse's `coins`); the router also banks the
   hive's own products it finds in the hoard (2.8's list has food, tools, medicine, coins, bait).  (Repair:) a stone
   that carries an `owner` or a `from` was taken from a person: a valuable kept by its identity as bait (2.8 lists gems
   with the bait), never banked as the hive's product; an untagged stone is the hive's.
8. **The goods capsule's fx is sent by logistics** (the Throatway is not live until D1.6).
9. **The mirror reads every chest before writing any** (2.8's per-chest order is write-if-unchanged, then reconcile):
   per chest the same, but a take or a gift in one chest is reflected by the others in the same pass.  It also runs at
   once while the player is near when hoard items leave by another hand (the 5-second pass stays the regular one), so
   a chest does not go on showing what is gone.
10. **The chest the player has open is not written** (it is still reconciled - at once, a take booked before the hive
    can draw on goods the player holds) **unless it offers more than the hive holds** (repair): then it is written over
    and the player's window is sent again through interact's own container message, so it never offers what is gone.
11. **A vault broken open**: what it last showed is booked as taken (`break_block` spills a container's inv; the design
    is silent, conservation is not).
12. **Reconcile debits only what a non-care hand may take** (repair; the builder's care=True fallback reached under the
    reserve - audit D3): above the reserve, nothing in a care debt.  Hoard things the router moved on since the write
    are debited from where they went.  What cannot be undone: a take racing a draw within one tick (the draw lands
    after the tick's logistics step, the take before the next): counted in `eco["stats"]["looted_short"]`, never taken
    from a reserve.
13. **Player-put food goes straight into `S["food"]`** (2.8: "food into the gut's queue"); hauled food goes through the
    router.
14. **New API beyond 2.8's list**: `collect`, `gullet_put`, `haul`, `arrive`, `pipeline`, `belt_speed`, `made_here`,
    `chest_rows`, `klass`, `product`; `take(..., out=)` returns things with their identity (O-4).

## Hand-offs (outside WP-15's files)

* **WP-21** (v1 kinds): in a v2 hive the loom should `logistics.put(hive, "plates"/"silk"/"lumen", n, dev)` (its row's
  tray: the parts then ride the belt) instead of `H.logi.store` (now the hoard, banked as the router sorts), and the
  cocoon's crack `put(hive, "geodes", n, dev)` (or `gullet_put` of its stones flagged `geode`); the frame keeps
  `drop_on_line` (it rides).  `economy.take_loot`'s `take:gem:1` names no stock (LOOT has `gems`): the frame's gem loot
  should take a stone with `logistics.take(hive, <gem key>, 1)`.
* **WP-23** (castes): the `collect` chore -> `logistics.collect(hive, dev)` -> carry -> `gullet_put(hive, deck, goods)`;
  `haul` -> `haul(hive, deck)` -> the stairs -> `arrive(hive, crate)`; `sort` -> `hoard_route(hive, n, by="drones")`;
  read `eco["fb"]["trays"]` / `["walk"]`.  HollowDeposit at a deck-2/3 gullet could `gullet_put` there (H.deposit ->
  store -> the hoard at once).
* **WP-30** (wiring): `manager.strip`/`_stow` could pass the person (`hoard_add(hive, items, why, owner=nid, frm=...)`)
  so stolen things keep their owner (store() has no owner argument).
* **WP-22** (Cantor v2): `logistics.pipeline(hive)` for goods in transit (economy.needs counts only trays);
  `take(hive, "bait", 1, why, out)` for a lure's bait (O-4: it leaves with its identity).
* **WP-29** (harness): `H.logi.beat(hive, now)` after each `beat2.run`.
* **The closer / Z1** (economy.py): `levels_msg` could carry `belt: logistics.belt_speed(hive)` (P-2 sends `tq` only;
  the browser cannot apply the rhythm factor or the 0.3 stop); `needs` could add `pipeline()`'s gullets, belts and
  capsules to its 0.8 x pipe.
* **D6.3 lexicon**: `hoard_route(hive, ROUTE_LEXICON * h, by="lexicon")` while a woman answers.
* **D1.6 throatway**: the goods capsules ride `eco["logi"]["fly"]`; the station's `goods: take:hoard (the capsule's
  crate)` needs the docked crate in the station's `proc["items"]` - the Throatway can take the docking over.
* **WP-31** (items): once `serum_vial ichor_vial haem_flask bloom_flask hush_resin design_slate clot_silk` exist,
  chests 2 and 3 fill by themselves (the mirror skips an item key the game does not have).

## Notes for the verifier

* Reproduce: `hrun wp15 light 120 tests/test_hollow_logistics.py`; mutations `hrun wp15 light 900
  /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp15/mutate.py <worktree> <scratch dir>`.
* The suite's world is a few cells (class World: blocks and tiles in loaded chunks) and an entity list; the hive is
  hollowstand's v2 hive with the plan meta's vaults, gullets, stations and decks and the belt lines as hive2 lays them.
* hivetwin --self-test's power-cut scenario sits on the v1 Cantor's 0.95 mark (`cantor._staff`): anything that adds a
  few lumen cells to a stand-in's battery flips it (see `b3c4a7b`).
* Known residual reds not this package's (compare with factory f66bdc4): test_hollow_aliens.py seed 777 section 5 and
  seed 4242 section 8 with some hash seeds (WP-23), test_hollow_captive_mind.py's 30 s mode check (WP-24).

## Post-merge fix (after the re-verifier's FAIL on five minors, Dec 19) - STATUS: FIXED (all five; acceptance green)

Branch `fp/wp15-r2` from the trunk `factory` at 380301b (it holds the merge 683a3f2), worktree
`.claude/worktrees/fp-wp15-r2`, every run through `hrun wp15-r2` (logs `runs/wp15-r2/logs/`), probes and notes under
`out/wp15-rv/postfix/`.  Only the package's two files, no .pyc; seven commits, every one signed (gpgsig) and ending with the two
attribution lines:

| commit | what |
|---|---|
| 8ec02f3 | E: a junk vault record never wedges the mirror |
| 10a9456 | D: checks for the repair's two untested guards (the watched long beat's fx, the from-only stone) |
| 292e519 | A: no chest offers cells a risen care reserve holds |
| 6764f5c | B: what a take outran is owed and paid, never made; `Logistics.after_beat` |
| 42a5aaa | C: the open vault's window to the tab that holds it |
| 47a2816 | a check that taken stones leave the gems' mix (a ported old mutation was green) |
| 283076d | the suite's header names its new sections (L9, L10) |

### First: every finding confirmed on the trunk, before any edit

| finding | the re-verifier's probe on 380301b | result |
|---|---|---|
| A reserve rise | rv1 (log 102743_16677) | CONFIRMED: reserve 2.40 -> 7.20, the open chest still offers 5 cells after 1, 10, 90 ticks; 5 taken -> 0.80 debited, 4.20 short.  (Its `open=False` rows take from a chest never held open at a tick: booked only at the next pass - see B.) |
| B one-tick race | rv9 (102800_16806) | CONFIRMED: 259.3 plates from nothing in 105 races / 600 s (phase 0, make 1, use 3); 0-2 otherwise.  My judgment differs from the re-verifier's: it can be closed inside logistics.py for every stock (below). |
| C `_show_open` | rv3 (102744_16702) | CONFIRMED: the window to tabA, tabB and the menu tab, and again with tab A's `close` queued. |
| D untested guards | rv7 (102803_16842) | CONFIRMED: RM1 and RM10 not caught (RM2, RM3, RM6 too). |
| E junk tile record | rv5 (102744_16724) | CONFIRMED: `not json`, `[1, 2]`, `"str"`, `null` -> mirror raises every time; chest 1 stuck at 10 plates of 15.  The suggested handling ("a bad record counts as not written: its contents become the hive's") is wrong for a mirrored chest: pf_e_unwritten - chest 1 shows the 10 plates of a stock of 10, its record read as not written -> the stock 20 (the mirrored goods banked twice).  Fixed the other way (below). |

### The fixes, each proved (a check red before and green after; its guard mutated red)

* **A (292e519).** `_mark` records what each stock chest *offers* of a stock (in its units) with the stock's reserve
  as it stood; `_dropped` holds `_free` (what a non-care hand may take: above the reserve, nothing in a care debt, not
  owed) against it - a stock fall, a new debt and a reserve rise all count.  The reserves (O(devices): lumen's care
  reserve, salt's, haem's) are worked out every tick only while the player holds one of the hive's vaults open (the
  only chest a hand can take from before the next pass; the one just opened at its first tick); otherwise the cheap
  form (the reserve as marked: a level, a debt, what is owed).  A fall that leaves a capped offer valid (100 plates, a
  stack of 32 shown) no longer re-runs the mirror.  Checks `sec_reserve_rise`: the reserve rises 2.40 -> 4.80 with
  chest 1 held open - at the next tick it offers the 3 cells above it, the window sent again, the 3 taken debited in
  full, nothing short; the same rise with the chest closed reads no reserve in five ticks and is written over at the
  first tick the chest is held open; a care draw on a closed chest's cells is seen at once by the cheap form.  Before
  (logistics.py at 10a9456): 2 FAIL; after: green; PA1-PA3 red.  rv1 now: the open chest offers 0 after the rise,
  conserved.  pf_rv1_closed (rv1's `open=False`: the 5 cells taken in one batch, never held open at a tick): booked at
  the pass - 0.80 debited above the new reserve, 4.2 owed, paid as cells are charged above the reserve; made from
  nothing 0.00; the battery never under the reserve.
* **B (6764f5c) - closed inside logistics.py for every stock.**  `_debit` takes at once only what a non-care hand may
  take; what the take outran (the beat's draw between the chest's write and the take's booking, a panel verb in the
  same batch, a chest opened and shut within one batch) is **owed** (`eco["logi"]["owed"]`, still counted in
  `looted_short`) and `_settle` pays it out of the stock's free goods as they come - a non-care draw, so never under a
  reserve and never in a care debt (D3) - at every beat and in the mirror before it writes (`eco["stats"]
  ["looted_paid"]`).  `_free`, `take()`, `stock_items` and the gems' mix count without what is owed, so no chest offers
  a stock while it is owed: at most one race is outstanding a stock, and a scripted client gains nothing it could not
  take from the next production anyway.  Saved with the hive, made sane from a junk save.  `Logistics.after_beat(hive)`
  (for WP-30 to call right after the beat) pays what is owed and writes a stale chest over at once (the open one too),
  so the beat's draws never race a take at all - which also covers the beat's takes of hoard things, which have an
  identity and cannot be owed.  Checks `sec_owed`: the race in the game's tick order - 1 of 10 plates debited at once,
  9 owed, nothing offered, `take`/`stock_items` 0, paid as plates are made (10 + 16 made - 9 used - 10 taken = 7
  left); the same with `after_beat` - 1 taken, nothing owed; a scripted client racing every pass for 50 s - every take
  booked, everything it outran paid back, never more than 3 owed at once; D3 - lumen owed is paid only above the care
  reserve.  PB1-PB8 red.  pf_rv9_owed (rv9's worst case, 600 s + 100 s of production): trunk 259.3 plates made from
  nothing; now 0 (12.4 outran a draw, 12.4 paid back); with `after_beat` none outran.
  [CORRECTED by WP15R3, 2026-12-23: "the beat's draws never race a take at all - which also covers the beat's takes of
  hoard things" is too strong.  `after_beat` protects every take made AFTER it.  A take made before the beat and not
  booked yet - a chest opened, emptied and shut within one batch of messages, a vault broken open - can still be
  outrun, `after_beat` or not: goods are owed as described, a hoard thing (it has an identity and cannot be owed) is
  handed out twice.  Numbers and the hand-offs that close it: runs/wp15r3/report.md, sections 3 and 6.]
* **C (42a5aaa).** `_show_open` sends the window only to connections that joined the game (`conn["player"]` set by the
  join) and, when `p.open` names its opener (`p.open["conn"]`, the connection's id), to that one alone.  Check: two
  joined tabs and a menu socket - the joined tabs only; once `p.open` names tab 2, it alone.  Before: 1 FAIL ([1, 2,
  3]); PC1-PC3 red (PC3 is the re-verifier's RM6).  pf_rv3_show_open: trunk tabA, tabB, menu; now tabA, tabB, and
  tabA alone once `p.open` names it.  The last step (a second joined tab, a rewrite racing the player's own `close`)
  needs interact.py to record the opener: hand-off below.
* **D (10a9456).** The code was right; the checks were missing.  `sec_post`: a watched long beat of 8, 60, 400 s - one
  fx for the one capsule still riding (dur 8.0, 4.0: the rest of its ride), none when all are up.  `sec_hoard`: a
  stone with only a `from` (a raid's haul, no owner) is bait, kept by its identity, the gems stock untouched.  PD1
  (= RM1) and PD2 (= RM10) red.
* **E (8ec02f3).** `_mir_of` reads only records the mirror writes (None otherwise); a sig in a difference that names no
  item (`_sig_item`: JSON of a dict with a string `k`, written as `_sig` writes it) marks the record junk too.  A junk
  record is **taken as what the chest holds** - nothing booked, the record put right, the chest mirrored as one held as
  last written - not read as never written (that banks the mirrored goods twice).  `_unsig` returns None for a junk sig
  and `_book` skips it (a broken vault's spill); a junk save's shown record keeps only sigs that name an item.  Check
  `sec_junk_tile`: 19 junk records (in chest 2, and in chest 1 over its own plates - a sig written otherwise, a count
  that is no count, a record that is no list) - nothing booked or raised, no goods banked twice, the record put right,
  chest 1 written with the 15 plates; the open chest's junk record put right at the next tick; a broken vault with a
  junk shown record.  Before (trunk): 3 FAIL (the third a JSONDecodeError); PE1-PE5 red.  rv5 now: every case "mirror
  ok; record fixed; chest 1 shows 15 plates".
* **47a2816.** Porting the old guard mutations whose lines this fix moved left one green: the mix forgetting the
  stones the player takes.  Check: the three sapphires chest 0 shows, taken - gems -3, the sapphires gone from the mix
  by their key.  Now red.

### The coordinator's focus

1. **D3 holds as a hard boundary.**  Every take path debits only through `ECO.draw(..., care=False)` (above the
   reserve, nothing in a care debt) and what is owed is paid the same way.  The re-verifier's RV2 fuzz, unchanged, on
   the fixed code (300 seeds x 400 ops: care draws into debts, non-care draws, banking, reserve rises, chests open /
   closed / reopened, takes and gifts, take-and-shut and open-another in a tick, JSON save/restore with a fresh
   `Logistics` mid-offer, passes): **0 D3 violations, nothing counted short** (it found 5.07 lumen before).  My
   pf_d3_fuzz (the same plus `after_beat` after half the draws, beats with the clock moving, a draw in the same batch
   as a take; invariants per logistics step, beat and after_beat, and a ledger balance at the end): **300 seeds, 0 D3
   violations, 0 goods made from nothing** (outran a draw: plates 28.1, salt 16.6, silk 26.4, lumen 3.0 - paid back
   26.9, 11.9, 25.7, 0 - still owed at the end 1.2, 4.7, 0.7, 3.0: waiting for free stock, never from a reserve).
   Several connections act on the one player and the one `p.open` (no new path); a restore mid-offer keeps what is
   owed (saved with the hive) and the first tick near the hall re-runs the mirror (no marks).
2. **Conservation: closable inside logistics.py alone - for every stock.**  The deferred debit above makes "no goods
   from nothing" an invariant for stocks, whatever the tick order and however often a scripted client races (each
   race is paid back before the stock is offered again; at most one outstanding).  What logistics alone cannot close:
   a **hoard thing by identity** that another hand takes in the same tick a chest still offers it (a bait take for a
   lure) - it cannot be owed.  No caller takes from the hoard on the trunk today; the tick order closes it for the
   beat's takes (`after_beat`, WP-30) and a take booked at take time for a panel verb in the same batch of messages
   (hand-offs below).
   [CORRECTED by WP15R3, 2026-12-23: not only "in the same tick".  The window lasts until the chest is written over or
   the take is booked: one tick for a chest held open, up to the next 5-second pass for a chest never held open at a
   tick and for a vault broken open.  `after_beat` closes the first alone; the others need the take booked as it is
   made.  "No caller on the trunk" holds for factory 3756b6c, but the Cantor v2 on fp/integ takes the lure's bait from
   the hoard in the hive's beat (cantor.py `_lure_bait`): it is live the day that merges.]
3. **`_show_open`**: fixed for the menu socket and ready for the opener (above); the rest is interact.py's.
4. **The goods post's closed form and the backlog cap**: unchanged (rv4 and rv8 re-run on the fixed code: no
   overlapping rides, no early arrival, at most one fx a deck a beat, <= 200 crates a beat, reload and clock-back
   safe); the watched long beat is now a check.  The re-verifier's observation (on a long beat deck 2 takes the
   pneuma headroom first, deck 3's crates wait or go by the Drones' stairs) stands as an observation: goods are delayed,
   never lost or made.

### Acceptance and the suites (hrun wp15-r2)

| suite | result |
|---|---|
| tests/test_hollow_logistics.py (light) x4: default, PYTHONHASHSEED 1, 77, 4242 | rc 0, ALL OK, 126 checks, 0.68-0.71 s (logs 110455_4655, 110503_4813, 110504_4846, 110505_4890) |
| tests/test_hollow.py (heavy) | rc 0, ALL OK, 105 checks, 141 s run (456 s with the wait for a lane; log 110127_2553) |
| tests/test_hollow_creative.py (heavy) | rc 0, all checks passed, 85 checks, 40 s run (log 110903_6671) |
| test_hollow_economy, test_hollow_words, test_hollow_registry, test_hive_v1_pin, test_hollow_background, hivetwin --self-test, tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/wp15-rv/postfix/harness | rc 0 each (105744 .. 105827) |
| the trunk moved while this ran (econz merged, e5e65e2; trunk 1a6ce4f): a scratch merge of fp/wp15-r2 into it | clean (only the two files); on the merged tree logistics ALL OK 126, economy rc 0, words rc 0, pf_d3_fuzz 40 seeds 0 violations 0 gaps; scratch worktree removed |
| mutations | mine 21 (PE1-5, PD1-2, PA1-3, PB1-8, PC1-3): 21 red; the repair's mutate2.py: 46 of 46 applicable red, its 4 moved lines (M3, M4, R1, R3) ported: red; the re-verifier's rv7: 6 of 6 applicable red, RM3, RM4, RM9 ported: red (RM2 is PX-M4's: `_dropped` reads the debt through `_free`) |

Cost (pf_step_cost, rv10's set-up - hoard 400, 300 entities, a shown stock drawn every second): no vault held open
0.113 ms mean (79 devices) / 0.119 ms (316); a vault held open 0.155 / 0.273 ms (the reserves every tick: O(devices),
only while a window is open); the trunk 0.191 / 0.262 and 0.163 / 0.146 (it re-ran the mirror on every fall).

### Hand-offs (outside WP-15's files)

* **WP-30 (wiring, manager.py)**: call `self.logi.after_beat(hive)` right after a hive's beat in `HollowManager.step`
  (after `_hive_beat` / `beat2.run`), every beat (cheap: it pays what is owed; it mirrors only near the Vault Hall).
  Its world test (test_hollow_factory_world.py): the player at the Vault Hall, a scripted open-take-shut in the tick
  after a beat that draws a stock chest 1 shows - `eco["stats"]["looted_short"]` stays empty with the call and is not
  (though paid back, `looted_paid`) without it: the test that fails while the beat runs after `logi.step` without
  `after_beat`.
  [ADDED by WP15R3, 2026-12-23: this call closes the hoard-identity window for the chest held open only.  A second line
  of WP-30's in the same file closes it for a vault broken open: `on_block_broken` runs `self.logi.mirror(hive)` when
  the broken block is a vault.  Both, with the interact hook below: runs/wp15r3/report.md, section 6.]
* **interact.py** (no package of the plan lists it; the coordinator routes it): `open_container` records the opener
  - `p.open = {"kind": "container", "pos": [x, y, z], "conn": conn["id"]}`; logistics already sends the refreshed
  window to that connection alone.  And, so a window the player just closed is not re-opened by a refresh racing the
  `close`: `_send_container(conn, refresh=True)` marking the message, and game.js (WP-12's file, a closer) refreshing
  only an open window on a refresh, never opening one.
* **The D-waves** whose panel verbs draw a stock a vault chest shows (economy.take_loot, panel draws): nothing needed
  for conservation (a vault take in the same batch is owed and paid).  A verb that takes hoard things by identity
  should go through `logistics.take` (the hoard); to rule out the same-batch double of a thing with an identity, WP-30
  can book vault takes at take time (an interact hook for the hive's containers).
  [CORRECTED by WP15R3, 2026-12-23: that hook is not only for the same batch: it is also what closes the up-to-5-second
  window of a chest opened, emptied and shut within one batch.  It must run `mirror(hive)` BEFORE the player's move and
  AFTER it: after the move alone, a chest held open still hands out what the beat's lure took.  A vault broken open
  does not pass through interact (the line above in the manager does it).  Snippet: runs/wp15r3/report.md, section 6.]

### Deviations from the re-verifier's suggested fixes (each with its reason)

* **B**: suggested "not closable cleanly in logistics.py; hand-offs and a test that fails while the beat runs after
  logi.step".  Closed in logistics.py for every stock (the deferred debit is neither of the two hacks it names - it
  takes nothing back from the player and hooks nothing into the session; it books the take in full against the
  stock's next free goods), plus `after_beat` with its stand-in check of the tick order and the WP-30 hand-off for the
  world test (manager.py is not WP-15's).
* **E**: suggested "a bad record counts as not written: its contents become the hive's" - that banks a mirrored
  chest's goods a second time (pf_e_unwritten); a junk record is taken as the chest's contents instead.
* **A**: suggested "once a tick or on the manager's beat"; the reserves are worked out every tick only while a vault is
  held open (the only chest a hand can take from), the cheap form otherwise - a closed chest's stale offer waits for
  its opening tick or the pass, and a scripted take that outruns it is owed and paid (pf_rv1_closed).
