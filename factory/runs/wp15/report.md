# WP-15 Logistics v2 (ECON, I-C) - builder's report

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
* **Goods capsules by pneuma**: while pneuma >= 0.3 crates of CRATE_N 6 units leave decks 2 and 3 (at most 200 a beat),
  0.004 pneuma each where a Lung is built (`economy.draw_line`; with no pneuma maker the line holds its founding value,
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
  debt stands.  The chest the player has open is never written.  A vault broken open spilled what it showed: taken.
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
7. **Values the design leaves open**: CRATE_N 6 units a crate (at most 200 crates a beat); TRIP_S 8 / 14 clock s
   (inside the Throatway's 5-20); HAUL_GH 2 / 3 gh a Drone's round trip; the router counts items (5 bread = 5 of its
   budget); the classes: medicine = cat medical or a potion with a healing effect and no poison, bait = valuables, gems,
   jewelry, relics (never a hive item), money = items tagged money (a purse's `coins`); the router also banks the
   hive's own products it finds in the hoard (2.8's list has food, tools, medicine, coins, bait).
8. **The goods capsule's fx is sent by logistics** (the Throatway is not live until D1.6).
9. **The mirror reads every chest before writing any** (2.8's per-chest order is write-if-unchanged, then reconcile):
   per chest the same, but a take or a gift in one chest is reflected by the others in the same pass.  It also runs at
   once while the player is near when hoard items leave by another hand (the 5-second pass stays the regular one), so
   a chest does not go on showing what is gone.
10. **The chest the player has open is never written** (it is still reconciled): the browser shows an open container
    from its last `container` message; writing under it would put other goods behind the slots the player sees.
11. **A vault broken open**: what it last showed is booked as taken (`break_block` spills a container's inv; the design
    is silent, conservation is not).
12. **Reconcile debits what was really taken**: above the reserve first; only when the stock moved since the write, the
    rest of what is there with no debt (`economy.draw(care=True)` capped at the stock - care=True only lets the draw
    reach under the reserve).  Hoard things the router moved on since the write are debited from where they went.  What
    cannot be undone: a consumer's draw between a write and a take larger than what is left (at most 5 s of
    consumption; the open chest only while it stays open).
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
