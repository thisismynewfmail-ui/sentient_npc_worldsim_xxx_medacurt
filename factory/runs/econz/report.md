# WP-ECONZ - the economy closer of phase I-C: the background tiers at their design cadences (ECON) - builder's report and repair

## Second repair after the re-verifier's FAIL (runs/econz/reverdict.md; Dec 19 10:00-)

Each finding was reproduced with the re-verifier's own probes first (runs/econz/reverify/), then fixed on `fp/econz` at
the root, each with a check that is red on d112e0c and green now, and a mutation that turns it red.  Commits (all
signed, each ending with the two attribution lines): a17ac2a, 04ab6e5, a612b0b, 1993de7, e919c61, fbf26cf, cee9ef4.  Files: the
same six (owncheck CLEAN); `hollowstand.py` and `hivetwin.py` untouched; background.py and beat2.py not touched by
this repair.

| # | finding (re-verdict) | confirmed | what was done | proof |
|---|---|---|---|---|
| A | bug - the settle's own makes (stored lines, the cisterns' inflow, `_adapt`) still integrated the end-of-beat occupancy and power factor over the whole beat | yes: q_make_landing - charge / sap 0.42 / 0.60 / 1.20, water 4.2 / 6.0 / 12.0 at beats of 1 / 20 / 120 s for 0.41 / 4.1; the SHED-crossing charge maker 0.152 / 0.101 / 0.0 | (04ab6e5) the window keeps each deck's power between two events (`ptl`: from, to, the bank at each end, band, dark, care fed) and `work_hours(dev, deck, n_end, mode)` integrates a device's occupants (the window's flows) x rate()'s power factor at its clock times - 1 in FULL, the bank / 0.6 below it (linear between events; FULL's floor is an event), nothing dark or, for a shed <= 2 kind, in SHED / RELEASE; a care kind by its deck's care fed then.  `made_over()` = the row's rate x per-head units x the rest of the rate (satisfaction, multiplier) x those hours: lines_settle's stored lines, `_water`'s inflow and `_adapt` read it; without a window the old whole-beat product.  (1993de7) a place emptied within the beat reads its women's own units as the window began (`occ0`, the window's copy with each move still ahead put back; `_per_head`, shared with `_demand`) | q_make_landing now 0.41 x 3, 4.1 x 3, SHED crossing 0.1526 / 0.1525 / 0.1525.  **econz Z8** (red on d112e0c): makers of charge, sap and water whose woman lands mid-beat (0.41 / 0.41 / 4.1 at 1, 20, 120 s); a tone-weighted maker whose woman moves out (1.8706 x 3); a shed-1 maker on a deck falling into SHED (0.1525 x 3); a shed-3 maker on a falling DIM bank (1.84 x 3); a cradle by its care fed until its cells run dry (0.0251 x 3).  **econz Z7** gains a tone-weighted eater whose woman moves out (3.7412 x 3; d112e0c 3.7424 / 3.764 / 3.836).  Mutants Z11 (retargeted), Z41-Z49 caught |
| B | minor - `_prune`'s refcount test off by one (a hive held once lost its table); beaten hives never freed | yes: q_prune2 - each alternate read pruned the other hive (count seen 3); q_prune3 - 600 table builds in 600 puts, 150 us a put; q_tabs_beaten - 4 of 4 settled hives freed, 0 of 4 beaten (`_IOQ` 4, `_BUD` 4) | (a17ac2a) the prune reads a probe first in the same loop (a fresh dict only an entry shaped like the cache's holds) and drops a hive only when its count is no more than the probe's: the threshold is measured on the running interpreter, never assumed.  Background's `_IOQ` / `_BUD` (WP-17's) hold every hive beat2 has beaten: documented in `_prune` / `forget()` and routed (WP-17 / WP-30 at a world's unload, with `economy.forget()`) - background.py's rights here are the remote cadence and the tiers' equivalence only | q_prune3: 0 builds in 600 puts, 10.7 us a put (1 after a device is made); q_prune2: both tables kept.  **econz Z1** new case: two hives held once each (as manager.hives holds them), read in turn outside a scope - 2 tables built in 8 reads (8 on d112e0c).  Mutants Z36 (retargeted: no prune) and Z40 (`n <= base + 1`, the old off-by-one) caught.  p9 now reads 3 tables / 4.7 MB after 8 dropped hives: hives dropped while their stand-in world was cyclic garbage not yet collected are let go at the first table build after the collector ran (the first repair's 1 table came from the off-by-one, which also threw live hives' tables away) |
| C | minor - three of the first repair's rules guarded by no check (R1 `let_go(order=True)`, R2 `let_out_cold`'s comfort filter, R3 `_pen_order`'s `full_ok`) | yes: rv_mutate R1, R2, R3 not caught (log 100306_3964) | (a612b0b) **econz Z9**: a care kind's woman in the world (a cradle on a dark deck, cells for ~4 s) set down at the dry time with her lit-pen order stamped then (4.0 s, the grace out at 11.5 s); past the reserve a Cocoon keeps its woman while the spring-held ward beside it lets go (the Cocoon is a growth kind: the routed WP-21 / WP-23 decision, pinned); every pen at its room, the woman in the world still ordered to a lit pen - at 1, 20 and 120 s | R1, R2, R3 caught (log 101952; in mutate.py as Z51-Z53) |

Found and fixed on the way (each with its own check and mutant):

* **A place emptied within the beat** (1993de7, above): made_over's first version - and the first repair's `_demand` -
  read the per-head units of a place whose women all left within the beat from the settle's occupancy, read after
  `background.ready` landed the beat's moves, so they fell back to the row's bare 1.0.  Found by Z8's tone-weighted
  leaving maker (1.8712 / 1.882 / 1.918).  Mutants Z47, Z48.
* **The dry time at a window's end** (a612b0b): cells that run out exactly at a window's end take no snap, so
  `power.dry_t` was never recorded (1 s beats with the dry on a beat boundary; only the record read it).  Found by Z9.
  Mutant Z50.
* **The window's care reserve** (fbf26cf): the full mutation run showed the first repair's Z38 ("the care reserve read
  again when a care device is touched") was never pinned - its earlier "catch" was a B6 timing line under load.  The
  rule behind it was off too: the window read `care_reserve(hive)` from the devices after the beat's landings, so a
  woman moved into a care place counted in the reserve from the beat's start and the battery's other discharge stopped
  early (a landing in an empty cradle at 163 s: 0.3011 / 0.3811 / 0.8611 cells left at 1 / 20 / 120 s).  The window now
  reads the reserve from its own record of who is where (`_reserve`); 0.2611 at every size.  **econz Z10** (from 7 and
  from 9.5 cells: the free cells reach the reserve before she comes, and after).  Mutants Z38 (retargeted), Z54.

Residues, named (none of them a live kind's today):

* The instantaneous lines other than heat read their targets as the beat ends (unchanged, deviation 11): transients.
* A maker's per-head units (tone, grip) and the rest of its rate (satisfaction, multiplier) are read once a beat; the
  satisfaction is the last settle's (2.4.1's order: lines before stocks) - a beat's lag when a stock runs short.
* The window's heat target reads a heat maker's own power factor as the ledger was last published within the window
  (no live heat maker draws power: the wheel and the furnaces need none).
* A kind's own make in its `work()` (`economy.made` over a span) reads the power factor as the ledger stands when the
  device is worked: the cursor works it after the ledger, so a span inside a long beat reads the beat's end (made() has
  no clock time; a `t` argument reading the window's power timeline is the way - routed to WP-21, whose kinds will put
  through it; no live kind calls made() today).  The first verifier named this in its finding 3; it was not written
  down until now.

Mutations (`runs/econz/mutate.py`, 56 guards, logs/103655_20035_mutate.log): **56 of 56 caught** - 48 by the econz
suite, 6 by the background suite, 2 by the economy suite, none by a timing line.  The first repair's runner is kept as
`mutate_repair1.py`.

### Cost after the second repair (the 267-device stand-in, CPU ms; A/B against d112e0c in alternating runs)

* The settle alone (no turns): 0.94-0.95 ms against d112e0c's 0.98 (round 1; round 2 hit a load spike on the branch,
  1.8 ms) - ECONOMY 9.6's 0.4 ms stays deviation 1.  The near beat alone (best of 5 x 120 beats, three alternating
  rounds): 1.49 / 1.62 / 1.51 ms against 1.62 / 1.72 / 1.61, its settle 1.04-1.12 against 1.11-1.20.
* bench.py (B6-like, best of 3): far 4.53 / 3.97 ms mean (max 6.37 / 5.58) against 4.00 / 3.99 (5.62 / 5.53); remote
  (120 s) 8.83 / 8.63 (max 9.15 / 8.89) against 9.56 / 8.64 - the same within the machine's load (3.3-4).
* The far beat over 1 / 10 / 30 / 60 / 100 / 150 / 200 / 267 / 300 devices: 0.17 / 0.31 / 0.43 / 0.64 / 1.19 / 1.88 /
  2.51 / 3.18 / 3.49 ms - linear, as before (0.16 .. 3.58).
* What B6's single-hive far-beat check measures is unchanged (30 far beats of the stand-in, best of three, the beat
  thread's CPU; <= 8 mean / <= 12 max): 4.99 / 7.93 ms in the final acceptance run at a load of 4, 4.22 / 5.99 earlier.
  The stand-in has no maker of a stored line or of water: made_over runs for its 21 vines and cradles (`_adapt`) only.

### Acceptance after the second repair (through hrun; logs in runs/econz/logs/)

| command | result |
|---|---|
| `hrun econz light 300 tests/test_hollow_background.py` | rc 0, ALL OK, 14-16 s (< 20), 1 XFAIL (B3: WP-21 / WP-22); B6 near 1.84 / 3.85, far 4.99 / 7.93, remote 9.03 / 9.55 ms (103609); 14 s on cee9ef4 (104820) |
| `hrun econz light 120 tests/test_hollow_economy.py` | rc 0, ALL OK, 2 s (one run at 3.40 s under a load of 4.3 failed only its own < 3 s line; d112e0c's tree runs it in the same 1.9-2.5 s) |
| `hrun econz light 120 tests/test_hollow_econz.py` | rc 0, ALL OK, 2-4 s (Z1-Z10) |
| `hrun econz light 200 tests/hivetwin.py --self-test` | rc 0 |
| `hrun econz light 300 tests/test_hollow_logistics.py` | rc 0 |
| `hrun econz light 300 tests/test_hollow_safety.py --unit` | rc 0 |
| `hrun econz light 300 tests/test_hive_v1_pin.py` | rc 0 (34 pinned digests: v1 hives unchanged) |
| `hrun econz light 300 tests/test_hollow_cantor2.py` | rc 0 |
| `hrun econz light 300 tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/econz/r2/eco` | rc 0, 10 checks (H2's gel spill 0.367 short of its target, as before the package) |
| `hrun econz heavy 1800 tests/test_hollow.py` (fbf26cf) | rc 0, ALL OK in 145 s, 105 ok lines, no Hollow errors (104413) |
| `hrun econz heavy 1800 tests/test_hollow_creative.py` (fbf26cf) | rc 0, all checks passed (42 s) (104642) |
| the light list again on cee9ef4 (the final tip: fbf26cf + a docstring) | rc 0 each (104820-104852) |
| mutations (`runs/econz/mutate.py`, 56 guards, on fbf26cf) | 56 of 56 caught (103655) |
| owncheck `--base 380301b --head fp/econz` | CLEAN (6 files) |
| the verifiers' probes on the final tree | q_make_landing 0.41 x 3 / 4.1 x 3 / SHED 0.1526, 0.1525, 0.1525; q_prune3 0 builds in 600 puts (9.0 us); q_tabs_beaten 4 of 4 settled freed, 0 of 4 beaten (routed); q_cycle_eat 5 band changes at the same clock times at 1, 20, 120 s and one 1200 s step, salt = its DIM hours; p3 2.46 x 3; p1_zeno 2.0 / 2.2 / 3.0 events a beat, 0 notes |

### Status log (second repair; kept current)

* 10:00 resumed on d112e0c with the re-verdict.  10:02-10:05 every finding reproduced with the re-verifier's own probes
  (runs/econz/reverify/): **A** q_make_landing.py - charge / sap 0.42 / 0.60 / 1.20, water 4.2 / 6.0 / 12.0 at beats of
  1 / 20 / 120 s (expected 0.41 / 4.1 at every size), the SHED-crossing charge maker 0.152 / 0.101 / 0.0; **B**
  q_prune2.py - every alternate read prunes the other hive held only by H.hives (refcount seen 3), q_prune3.py - 600
  table builds in 600 puts (150 us a put), q_tabs_beaten.py - 4 of 4 settled hives freed, 0 of 4 beaten ones (_IOQ 4,
  _BUD 4, _TABS 5); **C** rv_mutate.py R1, R2, R3 not caught, R4 (the right threshold) green (log 100306_3964).
  All three confirmed.
* 10:09 a17ac2a (finding B: the prune's threshold measured on a probe entry; econz Z1 held-once case - 8 builds in 8
  reads on d112e0c, 2 now; q_prune3 0 builds in 600 puts, 10.7 us a put).
* 10:18 04ab6e5 (finding A: the settle's makes over each woman's hours and the power factor at its clock times -
  _Window.ptl / work_hours, made_over in lines_settle, _water, _adapt; econz Z8, 6 checks red on d112e0c;
  q_make_landing 0.41 / 0.41 / 0.41, 4.1 x 3, SHED crossing 0.1526 / 0.1525 / 0.1525).
* 10:21 a612b0b (finding C: econz Z9 - the order at the dry time, the Cocoon kept beside the ward, every pen full;
  R1, R2, R3 caught; the dry time at a window's end recorded).
* 10:26 1993de7 (a place emptied within the beat by its women's units as the window began - made_over and _demand;
  found by Z8's tone-weighted leaving maker; Z7 gains a tone-weighted eater leaving).
* 10:29 e919c61 (Z8: a cradle's make by its care fed).  10:26-10:32 full mutation run: 54 of 55 - Z38 not caught (its
  first-repair "catch" was a B6 timing line).  10:33 fbf26cf (the window's care reserve from its own record; econz Z10;
  Z38 and the new Z54 caught).
* 10:36 light acceptance all rc 0; 10:37-10:43 full mutation run 56 of 56; 10:44-10:47 heavy test_hollow.py ALL OK (145 s),
  test_hollow_creative.py all checks passed (42 s); owncheck CLEAN.  10:48 cee9ef4 (made()'s docstring); light list
  again all rc 0.  10:49-10:52 timings (A/B against d112e0c, linear).

## Repair after the verifier's FAIL (runs/econz/verdict.md; the repairer, Dec 19 08:08-)

Every finding was reproduced with the verifier's own probe first (runs/econz/verify/), then fixed on `fp/econz` at the
root, each with a check that fails before and passes after and a mutation that turns it red (mutations.txt).  Commits
(all signed, each ending with the two attribution lines): 96718b4, 7a98464, 8f6297a, 620f4ed, 677f50e, e8bbf87, 6c386c6,
d112e0c.
Files: the same six (owncheck CLEAN); `hollowstand.py` and `hivetwin.py` untouched.

| # | finding (verdict) | confirmed | what was done | proof |
|---|---|---|---|---|
| 1 | MUST - the window chattered at the SHED/DIM boundary (4000 events a beat, a wrong fallback) | yes: p1_zeno 1102 / 1002 / 2002 events a beat at 1 / 20 / 120 s, 66 guard notes, 18 ms a beat; the 120 s run ended at bank 0.2942 vs 0.3 | **A hysteresis** (96718b4): a deck that fell under 0.3 lights its shed kinds again only at `DIM_BACK` = 0.32 (`BAND_UPAT`); the band is the deck's state (`held_band` at a window's start). SHED itself lifts the bank (its shed <= 2 kinds idle), so with the supply between the two needs the deck cycles 0.3 -> 0.32 -> 0.3 at a period of its own - the same clock times at every beat size, a handful of events a game hour; no other band changes what a deck draws. Chosen over a sliding mode (the shed kinds at a fraction): the kinds, the tile, the panel and `shed_now` read a discrete band; the stop/restart is a cause the player can see | p1_zeno now 2.0 / 2.2 / 3.0 events a beat, no note, 0.39 ms a beat, the same banks (0.3043-0.3044); p1d (B6's stand-in pinned at the boundary) 1.58 ms mean / 5.4 max (was 160 ms). **econz Z5**: five shed-1 knitters, 12 gh at 1 / 20 / 120 s: SHED at 21.0 s, DIM at 201.0, SHED 285.0, DIM 465.0 at every size, 1208 / 68 / 18 events for 600 / 30 / 5 beats, no note, bank within [0.3, 0.32]. Mutants Z27 (no hysteresis: 1.48 M events), Z28 (band from the bank alone at a window's start) caught |
| 2 | MUST - past the reserve a spring-held comfort ward kept its women on a cold dark deck (item (c), audit D3) | yes: p2 - sx_ward's 4 women held at heat 0.001, care fed 0.0, at 20 s, 120 s and one-day steps; sec_d3 asserted "the spring-held ward holds"; p8 - a care kind's woman in the world set down with no order | (7a98464) past the reserve (cells dry) on a dark deck whose halls are cold (heat < 0.7: the comfort lamps want power) the window lets every comfort kind that holds without power let its women out at that clock time (`let_out_cold` - the cells' dry moment or the heat's crossing of 0.7, both window events), each place worked to it; the dark decks' pass treats a comfort kind like a care kind while its deck is cold (`cold` passed in; `dark_moves` reads the heat line). Warm halls keep her (the comfort rule is warmth). In the world a woman so set down - or let go by the care kinds' let-go at the dry time (`let_go(order=True)`), or loose or penned on a dark deck with no ward free - gets a Keeper's order to the emptiest lit pen (`_pen_order`: `pen:<id>`, why "dark", prio 3, replacing a lower-prio order) | p2: the ward's 4 women in lit pens at 20 s, 120 s, one-day steps; p8: her order at the dry time at 20 and 120 s. **econz Z6**: let out at the heat's crossing 30.16 s at beats of 1 / 20 / 120 s and one game-day beat, all in lit pens; inside the grace (crossing 3.38 s, grace out 11.5 s) at 3.38 s; warm halls (a furnace that needs no power) keep them; the dark decks' pass alone: cold+dry 0 held, warm 2, cells 2; the woman in the world ordered to a lit pen. **economy sec_d3**: the ward's women let out with the care kinds, in lit pens, no care load left. Mutants Z29-Z32 caught |
| 3 | SHOULD - the stocks' demand, the care draws and the lines read the end-of-beat occupancy over the whole beat | yes: p3 - salt 2.52 / 3.6 / 7.2 at 1 / 20 / 120 s beats for 2.46 eaten | (8f6297a) the window records each deck's band timeline (`btl`) beside its flows; `busy_hours(dev)` integrates a device's occupants over the window while its deck let it work (power_factor's rule - dark, SHED for a shed <= 2 kind - at its clock times). `_demand` weighs each device's quantity by it (the per-head rate read as the beat ends); the gel care draw and the drinking water by each place's occupant-hours (`_head_hours`), the processes' water and the held's sap likewise. The other instantaneous lines (torque, rhythm, flow, nerve, calm) keep reading their targets at the beat's end - a documented residue (a transient within their 20-60 s tau; no live kind makes them yet - WP-21), in `lines_settle`'s docstring | p3 now 2.46 at 1, 20 and 120 s (the 1 s beat's one-beat lag gone too). **econz Z7**: a landing (ETA 199 s) 2.46 salt at every size; a powered shed-1 eater on a deck crossing into SHED 30 s in 1.80 salt at every size; a woman released by RELEASE 42.9 s in: gel 0.0214 at every size. Mutants Z33-Z35 caught |
| 4 | minor - B6's far bound raised past 9.6's own 12 ms max instead of a cheaper beat | yes (same suite, same load: branch far 4.79 / 8.60 vs factory 4.68 / 6.28) | (620f4ed) the window keeps each heat consumer's need and re-reads only the consumers an event touches (`_heat_init`, `_need_of`, `_hsum`; the makers - a few - read whole); the care reserve is read again only when a care or comfort device was touched; the cursor tests the stepped devices by a set from the device table (`economy.stepped_ids`) instead of a row lookup a device. B6's far check back at **9.6's 12 ms max**, the mean at <= 8 (twice 9.6's 4 ms, reported). The remote (120 s) beat keeps its own line (<= 16 / <= 24 and less CPU a game hour than far): 9.6 has no remote row, and its beat integrates 6x the far beat's clock time with the v1 Cantor deciding every remote beat (~2.8 ms) - a recorded deviation for the coordinator | heat values unchanged to the last digit (econz Z2: 0.82194 / 0.39879); far beat 4.21 -> 4.07 ms mean, remote 9.47 -> 9.08 quiet (parts.py, same machine state); B6 runs after the change: far 3.97 / 5.42, 4.64 / 7.16 at a load of 2.5 (<= 8 / <= 12). Mutants Z37, Z38 caught |
| 5 | minor - the window's record I/O outside background.io's per-beat cap, undocumented | yes: p4 (12, 12) in one 20 / 120 s beat, (6, 6) at 1 s; total (12, 12) at every size | documented and routed (677f50e): a written rule in economy's docstring (care and safety events at their clock times, bounded by RELEASE_EVERY, each holder of a deck gone dark, each dark deck's woman once; the same I/O in clock time at every beat size), named in B3's expected failure; routed to WP-22 / Z3. Not sent through the queue: it would move a release or a move out of the cold to a later beat | - |
| 6 | minor - one-day steps diverge from 20 / 120 s beats while the docstrings claimed equality | yes: p6 (D6's 3-day hive) first dark 65.02 gh in one-day steps vs 56.64 at 20 and 120 s (same final places) | claims corrected (677f50e): the window's docstring, background's EVERY comment and module docstring, doc_delta 1b - 20 s and 120 s beats take the near beat's decisions at its clock times; a one-day step keeps every clock rule and the care rules (D6) with an approximate power timeline (stepped turns at most TURNS_MAX, other devices in at most SUB_MAX steps, satisfaction and multipliers once) | - |
| 7 | minor - outside a scope put / cap_of O(N) a call | yes: p5 6.3 -> 73.9 us over 31 -> 601 devices | (677f50e) `_Tab.same` checks the records' identity and their (kind, deck) pairs in one C pass (operator maps; a record lacking a key falls back to the loop): ~1.5x cheaper (put 25 us at 401 devices, was 37.5; ~30 us `same` at 600). Still O(N): an O(1) check needs a device-set generation in the device framework (Devices.make / remove / a record replaced) or the world's device round held in `economy.scope` - routed to WP-21 / WP-30 (in the scope's docstring) | econz Z1's staleness checks hold, plus a deck change with a deckless junk record in the set (6c386c6: the fallback path). Mutants Z14, Z15, Z15b, Z39 caught |
| 8 | minor - `_TABS` kept up to 64 dropped hives alive | yes: p9 8.9 MB for 8 dropped large hives vs 2.0 | (620f4ed) a dropped hive's kept table is let go when the next table is built (`_prune`: the cache's own reference the last - CPython's count; skipped where there is none) and `economy.forget()` lets every one go (for the manager's world unload - routed to WP-30) | p9: 1 table left (the last hive's, until the next build), 2.9 MB. **econz Z1**: 4 of 4 dropped hives freed, a held hive's table the same object, `forget()` empties it. Mutant Z36 caught (0 of 4 freed) |

Not findings, checked and left: the cocoon (a growth kind, not care nor comfort, holds without power, body warmth 1.2)
keeps its woman on a dark deck as before - (c) and D3 name care and comfort places; noted for WP-21/WP-23.  In the
world a Keeper who finds the ordered lit pen full leads her to the nearest pen with room, which may be on a dark deck
(alien_actions: WP-23's).

### Cost after the repair (the 267-device stand-in, CPU ms; A/B against 8551129 in alternating runs, out/econz/ab2)

* The settle alone (no turns): 0.97-1.05 ms against 8551129's 0.93-1.11 in the same rounds (the machine at a load of
  3.5) - the builder's 0.94 kept (the repair's demand path and heads first cost ~0.1 ms; d112e0c's quiet paths took it
  back).  ECONOMY 9.6's 0.4 ms stays deviation 1 (Z3).
* The far beat: 3.86-3.94 ms against 3.94 (round 1; round 2 a load spike on A), its power_settle 1.02; the remote
  beat 10.58 against 10.48 at that load, its power_settle 3.44 against 3.87 (the incremental heat target) - the window
  cheaper, the beat's total the same within the machine's noise; 4.07 / 9.08 ms quiet earlier (parts.py).
* The far beat over 1 / 10 / 30 / 60 / 100 / 150 / 200 / 300 devices: 0.17 / 0.29 / 0.41 / 0.62 / 1.15 / 1.92 / 2.34 /
  3.21 ms (linear.py at a load of 4.5; 267 gave a 4.25 spike) - linear, as the builder's 0.16 .. 3.58.
* **What B6's single-hive far-beat check measures now**: 30 far beats (20 clock s, every device's turn) of the stand-in,
  best of three runs, the beat thread's CPU time (the ledger with the power makers' and cells' makers' turns inside
  it, the cursor over the rest, the v1 Cantor's decision every other beat, beat2's other steps) against mean <= 8 ms
  (twice 9.6's 4, reported) and max <= 12 ms (9.6's own): 4.15 / 5.69 at a load of 4 (1.9x / 2.1x headroom), 3.97 /
  5.42 quieter; the trunk's failing 4.89 / 8.82 passes it.  The 120 s remote beat (9.0-12.4 ms mean) is checked on its
  own line (deviation 8).

### Acceptance after the repair (through hrun; logs in runs/econz/logs/)

| command | result |
|---|---|
| `hrun econz light 300 tests/test_hollow_background.py` | rc 0, ALL OK, 13-20 s (< 20 s; 19-20 s only at a load of 3+), 1 XFAIL (B3: WP-21/WP-22, the window's I/O named); on the final tree (d112e0c, load 4): B6 near 1.58 / 3.53, far 4.15 / 5.69 (<= 8 / <= 12), remote 9.02 / 9.40 ms, 16.6 s |
| `hrun econz light 120 tests/test_hollow_economy.py` | rc 0, ALL OK, 2.0 s (one run 3.03 s at a load spike: the suite's own < 3 s line; reruns 2.00-2.03) |
| `hrun econz light 120 tests/test_hollow_econz.py` | rc 0, ALL OK, ~2 s (Z1-Z7) |
| `hrun econz light 200 tests/hivetwin.py --self-test` | rc 0 |
| `hrun econz light 300 tests/test_hollow_logistics.py` | rc 0 |
| `hrun econz light 300 tests/test_hollow_safety.py --unit` | rc 0 |
| `hrun econz light 300 tests/test_hive_v1_pin.py` | rc 0 (v1 hives unchanged) |
| `hrun econz light 300 tests/test_hollow_cantor2.py` | rc 0 |
| `hrun econz light 300 tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/econz/rep/eco` | rc 0 (10 checks; H2's gel spill 0.367 short of its target, as before the package) |
| mutations (`runs/econz/mutate.py`, 41 guards) | 41 of 41 caught (mutations.txt; Z15 after its fallback check was added; Z33-Z35 and the new Z34b rerun on d112e0c) |
| owncheck `--base 380301b --head fp/econz` | CLEAN (6 files) |
| heavy: `tests/test_hollow.py`, `tests/test_hollow_creative.py` on d112e0c | rc 0 ALL OK in 155 s (no Hollow errors); rc 0 all checks passed in 37 s - see "Heavy runs after the repair" |



Branch `fp/econz` (worktree `.claude/worktrees/fp-econz`), base `factory` @ `683a3f2`, the factory tip merged in at the
resume (bdbf2b1).  Python always `PYTHONDONTWRITEBYTECODE=1 python3 -B`; every suite and tool through `hrun econz ...`
(logs in `runs/econz/logs/`); probes and outputs under `/tmp/claude-0/s/700943689241/scratchpad/factory/out/econz/`
(`probe/` the first builder's, `probe2/` mine).  Every commit signed (`gpgsig` checked after each) and ending with the two
attribution lines; worktree clean; no `.pyc` touched.

## Summary

The remote tier now beats at ECONOMY 9.1's 120 s (`background.EVERY == EVERY_DESIGN`) and a remote hive is the same hive
as a near one: the ledger settles each beat in closed form within it, whatever its length.  The decks' power runs event
by event inside the beat (`economy._Window`: between two events every rate is constant, so the banks, the cells and each
deck's heat move in closed form and the next event's time is exact), and everything that was a per-beat rule is now a
clock rule with its places worked to its time: RELEASE one device every `RELEASE_EVERY` (1 clock s, 2.5's "one device a
beat" at the near cadence), FAILED's holders the moment a deck goes dark and its care kinds the moment the cells run dry,
a dark deck's women `DARK_GRACE_H` after it went dark, decks 1 and 2 lit again `TRUNK_BACK_H` after deck 3 and they
stood so, the comfort lamps switched when a deck's heat crosses 0.7.  The settle reads the beat being settled: the
moves land at their ETAs before it (`background.ready`), and the devices whose output the window integrates - the power
makers and the makers of cells (`economy.stepped`) - take their turns *inside* the window at their own cadence
(`background.turn_steps`: every 20 clock s while one holds someone), each with the ledger as it stands then, so their
generation, their cells (a frame's gems) and whoever they let go enter at their times; the window's own record of who
is where (the heat target's, RELEASE's order's) counts each woman in her old place until her ETA, as the draws do.  Past
the care reserve no woman stays in a cold care device: she goes to a ward or a lit pen, past its room if every one is
full.  The per-beat scope
(`economy.scope`) keeps the device table from beat to beat, checked so it can never go stale (new checks prove each
guard).  `levels_msg` carries the belts' speed; `needs()` counts the goods in transit.

Every expected failure owned by WP-05/closer in `tests/test_hollow_background.py` is a check now (EQ along the day at
120 s, B-EQ over 3 days at 120 s, D6's past-the-reserve lines at 120 s and in one-day steps); B3's whole-beat I/O
(WP-21/WP-22) stays an expected failure with its owners named.  The D6 dark hive runs dry at 6.313 gh at 1 s, 20 s,
120 s and one-day steps alike; its 14 wards' women are let out that same moment at every step size.

## Commits (on top of the first builder's 30be72f and WIP 7500940, after the resume merge bdbf2b1)

| sha | subject |
|---|---|
| f8c7076 | Hollow economy: the power makers' and cells' makers' turns taken inside the ledger's window |
| 060d17d | Hollow economy: the settle's own makes over each place's occupant-hours; staffing by worked spans |
| e09856b | Hollow economy: the heat line and the cells' snaps exact within the beat; the remote tier's checks |
| 41f0e7e | Hollow economy: a dark deck's women to a lit pen crowded or not; the belts' speed and the goods in transit |
| b4e2f57 | tests/test_hollow_econz.py: the closer's own rules - the scope never stale, the ledger's clock rules, warmth, the belts |
| 3d38484 | Hollow economy, beat2, background: the docstrings say the beat's closed form as it now is |
| c1b59c5 | Hollow economy, background: the window's and work_one's docstrings name the turns, not ready()'s noted generation |
| f40bf7a | Hollow economy: the window's heat target and RELEASE's order read who is where at the loop's clock |
| 8551129 | tests: the heat line at her ETA, the cells dry inside the grace, B6's headroom |

Files: `sentient/hollow/economy.py`, `sentient/hollow/background.py`, `sentient/hollow/beat2.py`,
`tests/test_hollow_background.py`, `tests/test_hollow_economy.py`, `tests/test_hollow_econz.py` (new).  `hollowstand.py`
and `hivetwin.py` untouched.

## What the first builder left, and what I kept or changed (the resume review)

* **30be72f (economy.scope, made() on the device's own occupancy)**: kept; the table grew (draw lists per deck, stock
  eaters, heat, multipliers, water, stepped devices, the caps) and is now kept from beat to beat (`_kept`, below).
* **7500940 WIP (the event window, `background.ready` pre-working the power makers, `work_to`/`put_at`, `_held_hours`,
  dark moves at fail_t + grace, RELEASE in clock time, (c) let-out)**: the window design kept and finished.  Bugs found
  and fixed: (1) `let_go` counted the women after working the device to the release, so a device whose own work let her
  go stopped RELEASE's pacing (the economy suite's E2 window of 2.5 s let only 2 of 3 go); (2) `_next` let a RELEASE or
  a dark-deck event found after a cells' event keep that snap, so the cells were snapped to the reserve or to 0 at the
  wrong time (the dark hive lost 0.75 cells in its first 20 s beat; the end of EQ's day 0.37 cells off at far); (3)
  `ready()` pre-worked the power makers with the previous beat's ledger and their cells came after the window (B-EQ:
  8 cells unconsumed at 48 gh at 120 s) - replaced by turns taken inside the window; (4) the heat line was read once a
  beat, so the comfort lamps of a dark deck's wards were missed for a whole one-day step (the reserve lasted 6 % longer
  than at 1 s beats) - now in closed form in the window; (5) `_adapt` made the cradle's resin for whoever held a place
  at the beat's end (a woman landing mid-beat counted for 120 s) - now over each place's occupant-hours; (6)
  `_held_hours` claimed exact staffing but missed the releases a device's own work makes in the cursor - dropped
  (nothing read it; the suite measures staffing from the worked spans).  Test fallout the WIP left: B1 (cadence), B2
  (its stub now has no beat timeline), D6 (the women moved to a lit pen are a third state).

## The work, item by item (the coordinator's list)

* **(a) the settle on the beat being settled** - `background.ready` lands the due moves at their ETAs first (each place
  worked to its ETA) and returns `{"t0", "land", "turns": True}`; the window counts each woman in her old place until her
  ETA and in the new one after it (`pin`/`pout`), and takes the turns of the stepped devices at their clock times
  (`turn_steps`; `_turns`: the ledger published, the device worked to now, its generation, its cells and its departures
  read back).  The cursor passes over stepped devices in such a beat unless overdue (2 x CURSOR_FULL).  A settle called
  alone (the economy suite, tools) takes no turns and works no device.  Proof: EQ's start-up cells 22.87 / 22.88 / 22.88
  at 1 / 20 / 120 s (were 23.66 / 22.88 / 17.76 before the resume); EQ and B-EQ at 120 s hold (below).  The window's
  occupancy (what the heat target and RELEASE's order read) is its own copy with each landing still ahead undone
  (`_set_occ`), read again for every device an event touches and after the dark decks' moves: found by the mutation
  run (below) - a woman landing in a heat maker 30 s into the beat left deck 2's heat at 0.926 at 120 s against 0.826
  at 1 s beats; now 0.82194 at 1, 20 and 120 s (leaving it: 0.39879), econz Z2 (f40bf7a).
* **(b) RELEASE and FAILED by time** - RELEASE one device every `RELEASE_EVERY` = 1 clock s while the deck stays there
  (E2: beats of 0.5 s and one window of 2.5 s let the same three go; the labor hive's three at 0, 0.75, 1.75 s); a deck's
  powered holders let go the moment it goes dark, its care kinds the moment the cells run dry, each place worked to that
  time (econz Z2: the care kinds' 14 women let out at 315.7 s at 20 s, 120 s and one-day beats; and with the cells dry
  4.25 s in, inside the dark decks' grace, let out at 4.25 s at 1 and 20 s and in one 50 s beat - not at the grace's
  end - and in a lit pen once it is out).
* **(c) no woman left in a cold care device** - once the reserve is spent a woman in a care kind of a dark deck is let
  out to a ward or a pen of a lit deck - the emptiest lit pen even past its room (`_lit_pen(full_ok)`); the loose and
  penned of a dark deck likewise (econz Z3: every pen full, the 14 go to lit pens, the fullest 6 past its room; D6: none
  held unfed at any step size).
* **(d) DARK_GRACE_H and TRUNK_BACK_H in closed form** - both are window events at their clock times (econz Z2: decks 1
  and 2 lit at 40.0 s in beats of 1, 20, 120 s and a game day; a deck dark at 6.4 s at every size and its women moved at
  18.93 s - 12.5 s later - at every size).  The heat line too: `_heat_want` + exp(-dt/TAU) within the window, the comfort
  lamps switched at the crossing (D6's dry time 6.313 gh at every step size).
* **EVERY['remote'] = EVERY_DESIGN['remote'] (120 s)**; `CANTOR_AT` remote 120.  The XFAILs turned into checks (EQ along
  the day, B-EQ, D6 x2); B3's stays (WP-21/WP-22).
* **(e) the per-beat scope and its cost** - `economy.scope(hive)` (beat2 holds it over the beat; settle and the cursor
  over their turn alone); the device table kept from beat to beat (`_TABS`, at most 64 hives): taken at a scope's first
  read only when `fresh` (the same devices dict, as many devices, the rows' generation, every one of its kinds' registry
  rows the same object) and `same` (every device the record it was built from, of its kind and deck); within a scope the
  set is checked at every read; `invalidate(hive)` (beat2 after growth) makes the next read check it whole; the stocks'
  caps kept with the broken flags they were built on; occupancy, broken flags and state read live.  `made(..., occ=None)`
  reads the device's own occupancy (`occ_of`).  Proved by econz Z1 (a device grown and broken within a scope, a record
  replaced, a deck changed, a row replaced, the rows cleared, invalidate, occupancy live, the table kept while nothing
  changed) and by mutations Z12-Z17.
* **(f) the belts and the pipeline** - fits P-2 at no cost: `levels_msg` carries `belt` (logistics.belt_speed, blocks a
  second, steps of 0.05; 0 under torque 0.3); `needs()` counts `logistics.pipeline`'s belts, gullets and capsules in its
  0.8 x pipe beside the trays (`_pipe`).  econz Z4, economy suite P-2.

## Numbers (the 267-device stand-in, 110 women; CPU ms, best of 3; `out/econz/probe2/bench.py`, `linear.py`)

| what | before (WP-17 / the WIP) | now |
|---|---|---|
| the settle alone, no turns (ECONOMY 9.6: 0.4) | 1.8-2.9 | **0.94** (1 / 20 / 120 s beats alike) |
| the ledger inside a far beat (with the stepped devices' turns, moved from the cursor) | 2.9 (WIP) | 1.6 |
| B6 near beat, mean / max (<= 3 / 8) | 2.3-2.7 / 3.3-4.5 | 1.50 / 3.42-3.50 (ledger 1.03) |
| B6 far beat, mean / max (<= 8 / 16 - **12 since the repair**, 9.6's own max; 9.6's 4 mean reported) | 4.1-5.6 / 5.2-7.0 (trunk once 4.89 / 8.82 under load) | **4.23-4.45 / 5.7-6.3** (cursor 1.14-1.20, ledger 1.63-1.73, the v1 Cantor ~1 ms of it every other beat); 5.10 / 8.77 under a load average of 5 |
| the remote beat (120 s), mean / max (<= 16 / 24, and less a game hour than far) | 8.8-9.1 / 9.0-10.9 (WIP) | 9.35-9.63 / 9.5-9.9; 3.9 ms of CPU a game hour against far's 10.6; 10.70 / 15.08 once under load (the old <= 12 max failed then) |
| three hives within 400 blocks: near / far (max) | 2.6 / 8.2 | 1.54-1.59 / 6.6-7.2 |

The heat-target fix (f40bf7a) costs nothing measurable: the remote beat's parts timed A/B interleaved on scratch copies
(c1b59c5's economy.py against f40bf7a's, 3 rounds, 30 remote beats each): settle 4.26-4.54 ms before, 3.96-4.06 after
(the machine's noise; `out/econz/probe2/parts.py 120 30` in `out/econz/ab/{A,B}`).

The far beat over 1..300 devices (the v1 Cantor held off: not the economy's), linear at ~0.012 ms a device:

| devices | 1 | 10 | 30 | 60 | 100 | 150 | 200 | 267 | 300 |
|---|---|---|---|---|---|---|---|---|---|
| far beat mean (ms) | 0.16 | 0.29 | 0.42 | 0.65 | 1.18 | 1.94 | 2.40 | 3.26 | 3.58 |
| its settle (ms) | 0.11 | 0.15 | 0.22 | 0.31 | 0.68 | 1.08 | 1.21 | 1.61 | 1.70 |

**What B6's single-hive far-beat check measures now**: 30 far beats (20 clock s, every device's turn) of the 267-device
stand-in, best of three runs, the beat thread's CPU time - the ledger with the power makers' and cells' makers' turns
inside it (1.6-1.7 ms), the cursor over the rest (1.1-1.2 ms), the v1 Cantor's decision every other beat (~1 ms) and
the rest of beat2 (moves, growth, gallery, drift); bounded at mean <= 8 ms (twice ECONOMY 9.6's 4 ms, which is
reported) and - since the repair - max <= 12 ms, 9.6's own max: after the repair's savings 4.0 / 5.4 ms quiet (2x / 2.2x
headroom), 4.6 / 7.2 at a load of 2.5 - a doubled cost is caught, a shared machine's load is not.  The trunk's single check bundled the 120 s remote beat's max (<= 12) with the far numbers: that part is what
failed under load (the remote beat runs 9.4-9.9 ms; it hit 15.08 once here at a load average of 5).  The remote tier
has its own check now: mean <= 16, max <= 24 and less CPU a game hour than the far tier (3.9 against 10.6 ms) - the
design's point of the remote tier.

## Acceptance (through hrun; logs in `runs/econz/logs/`)

| command | result |
|---|---|
| `hrun econz light 300 tests/test_hollow_background.py` | rc 0, ALL OK, 14.3-15 s (< 20 s), 1 XFAIL (B3: WP-21/WP-22) |
| `hrun econz light 120 tests/test_hollow_economy.py` | rc 0, ALL OK, 2 s (< 3 s) |
| `hrun econz light 120 tests/test_hollow_econz.py` (new) | rc 0, ALL OK, 1.0-1.3 s |
| `hrun econz light 200 tests/hivetwin.py --self-test` | rc 0 |
| `hrun econz light 120 tests/test_hollow_logistics.py` | rc 0 |
| `hrun econz light 300 tests/test_hollow_safety.py --unit` | rc 0 |
| `hrun econz light 300 tests/test_hive_v1_pin.py` | rc 0 (a v1 hive unchanged) |
| `hrun econz light 300 tests/test_hollow_cantor2.py` | rc 0 |
| `hrun econz light 300 tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/econz/eco3` | rc 0 (10 checks, H2's gel spill share 0.367 short of its target as before the package) |
| also: test_hollow_words, test_hollow_registry, test_hollow_lines, test_hollow_panel --unit, test_hollow_panel_math | rc 0 each |
| heavy: `hrun econz heavy 3000 tests/test_hollow.py`, `tests/test_hollow_creative.py` | see "Heavy runs" below |

## Mutations (plan 4.2; `runs/econz/mutate.py`, output `runs/econz/mutations.txt`)

This package's guards removed one at a time in scratch copies, each run against the econz, economy and background
suites (the first red stops it): Z1-Z23 (RELEASE's count, the window's turns, their cadence, the snap fix, RELEASE per
window, the grace and the trunk at the window's end, the care kinds kept when the cells run dry, no lit pen past its
room, the heat read once a beat, the makes over the whole beat, the scope's five checks and invalidate, the cursor
working the stepped devices too, the belts, the pipeline, the remote cadence, the heat target never read again, a
turn's cells lost) and Z24-Z26 (the window's occupancy: the arrivals ahead counted from the beat's start, a departure
ahead not put back, the dark moves leaving the heat target as it was).

* First run (on c1b59c5): **20 of 23 caught**.  The three survivors:
  * **Z4** was an equivalent mutant: it removed `_next`'s guard "a snap past the window's end is dropped", which could
    never fire (`best` starts at t1 and a snap is only taken strictly before every other candidate).  The guard is
    gone (f40bf7a) and Z4 now re-creates the bug e09856b fixed (the clock's other events weighed after the cells'
    snap is chosen): caught (econz Z2's dark-cradle case).
  * **Z8** (no care let-go when the cells run dry): the dark decks' pass at the same event let the women out anyway
    whenever the grace was already out - every existing case.  New check: the cells dry 4.25 s in, inside the grace
    (econz Z2) - caught.
  * **Z22** (the heat target never read again): no check moved a heat device within a beat.  The new checks (a woman
    landing in / leaving a heat maker mid-beat) caught it - and found a real bug: the window counted the beat's
    landings in their new places from the beat's start for the heat target (0.926 at 120 s against 0.826 at 1 s
    beats) - fixed in f40bf7a; Z24-Z26 guard the fix.
* Targeted run on f40bf7a / 8551129 (Z4, Z8, Z22, Z24, Z25, Z26): **6 of 6 caught**.
* Final full run on 8551129 (all 26): **26 of 26 caught** (151 s; `mutations.txt`) - first red in the econz suite 18, the background suite 6, the economy suite 2; each line names the check that went red.

## Deviations from the plan and the design (each with its reason)

1. **The settle proper is 0.94 ms on the 267-device stand-in, not ECONOMY 9.6's 0.4 ms** (WP-17 measured 1.8-2.9).
   Pure-Python passes over every drawing, eating, heated and multiplied device cost ~3.5 us a device; the near beat (1.5
   ms) and the far beat (4.2 ms, ~1 ms of it the v1 Cantor) meet B6's bounds.  The rest needs a vectorised ledger -
   for Z3's performance pass.
2. **The stepped devices take their turns every CURSOR_FULL (20 s) while they hold someone, at most TURNS_MAX = 12 a
   beat** (a one-day step: every 100 s) - not the cursor's 3 steps of 40 s: with 40 s turns the frames' gem cells
   reach the battery in 40 s lumps and B-EQ's cells at 120 s fail (2.29 of tolerance, measured).  Cost: ~1 ms more a
   120 s beat on the stand-in.
3. **RELEASE_EVERY = 1 clock s**: ECONOMY 2.5's "one device a beat" read at the near cadence (9.1: the near beat is
   the reference), a rate in clock time.  A far hive in RELEASE lets more go in one 20 s beat than it did (one), at the
   times a near one would.
4. **The suite's staffing is the worked spans** (`Staffing`): the clock time each woman out of the world was worked in
   each kind (every span her kind's bg was given) plus, for whoever is held, the time since her place last worked her.
   A count at each beat's end put a woman who moved within a beat in her new place for all of it (up to 120 s a move
   at the remote cadence): a measure of the beat, not of the hive.
5. **The ledger's held-hours stat (WIP) dropped** (unread; inexact for the cursor's own releases).
6. **A lit pen past its room**: `pen_put_record` has no room check; a pen past its room holds the women a dark deck
   gives up rather than leave them in the cold (c).  With no lit pen at all a woman let out of the world stays where she
   was set down (none of today's hives lacks surface pens).
7. **D6's past-the-reserve scenario starts its decks failing at once** (banks 0.06): with banks at 0.12 the decks fail
   only after the cells run dry and the care kinds let go at that same instant, so "kept on the reserve, then let out"
   was never exercised; the check also requires >= 10 women kept on the reserve.
8. **B6's bounds** (revised by the repair): the far beat at mean <= 8 (was 6; twice ECONOMY 9.6's 4 ms, which is
   reported) and max <= 12 ms - 9.6's own max (the builder had raised it to 16; the verifier's finding 4); the remote
   tier's 120 s beat on its own line at mean <= 16 / max <= 24 and less CPU a game hour than the far tier (9.6 has no
   remote row; the trunk held its max to 12 inside the far check - the part that failed under load, 15.08 once here;
   the remote beat integrates 6x the far beat's clock time and the v1 Cantor decides every remote beat, ~2.8 ms) - for
   the coordinator to accept as recorded.
10. **SHED's way back up at 0.32** (the repair, finding 1): ECONOMY 2.5's table has SHED 0.15-0.3 and DIM 0.3-0.6
   with no hysteresis; a deck in SHED climbs back to DIM only at `DIM_BACK` = 0.32 - without it the band itself
   flips the slope at 0.3 and the closed form has no next event (the per-beat bands toggled once a beat: the beat's
   rhythm, not the hive's).
11. **The instantaneous lines other than heat** read their targets as the beat ends (the repair, finding 3, residue):
   a landing late in a long beat moves torque, rhythm, flow, nerve or calm up to a tau early - a transient; no live
   kind makes them yet (WP-21).  The uses - the stocks, the gel, the water, the held's sap - are over each woman's
   hours; (second repair) so are the makes - the stored lines, the cisterns' inflow and the makes no v1 code makes, over
   each woman's hours and the power factor at its clock times (made_over) - see deviation 13 for what a make still
   reads once a beat.
12. **In the world a woman set down on a dark deck past the reserve (or loose or penned there with no ward free) gets a
   Keeper's order to a lit pen** (the repair, finding 2): `pen:<id>`, why "dark", prio 3; a Keeper finding that pen
   full leads her to the nearest pen with room (alien_actions, WP-23's) - possibly a dark deck's.
9. **The economy suite's NaN-junk test** replaced the first three "0.9" substrings in the JSON - one fell inside a
   longer number after the heat line moved; it now replaces whole numbers only.
13. (second repair) **What a make still reads once a beat**: a maker's per-head units (tone, grip) and the rest of its
   rate (satisfaction, multiplier - the satisfaction the last settle's, 2.4.1's order of lines before stocks); the
   window's heat target reads a heat maker's own power factor as the ledger was last published (no live heat maker
   draws power); and a kind's own make in its `work()` (`economy.made` over a span) reads the power factor as the
   ledger stands when the device is worked - after the ledger in a long beat (routed to WP-21: a `t` argument reading
   the window's power timeline).  No live kind is affected today.
14. (second repair) **The kept tables of hives beat2 has beaten stay until background lets them go**: background's
   `_IOQ` and `_BUD` (WP-17's) hold each hive record beat2 has beaten; economy's prune frees only hives nothing else
   holds.  Routed: a world's unload clears background's tables with `economy.forget()` (WP-17 / WP-30).

## Heavy runs

| command | on c1b59c5 | on 8551129 (final) |
|---|---|---|
| `hrun econz heavy 1200 tests/test_hollow.py` | rc 0, ALL OK, 204 s | rc 0, ALL OK in 158 s (162 s wall), no Hollow errors in the log |
| `hrun econz heavy 1200 tests/test_hollow_creative.py` | rc 0, 158 s | rc 0, all checks passed (39 s) |

The known reds of other packages (test_hollow_aliens.py seeds 777/4242 - WP-23; test_hollow_captive_mind.py's 30 s mode
check - WP-24; test_hollow_plan_msg.py sec_place; test_display_stand.py under load; test_hollow_capsule_place.py) were not
run: none touches this package's files.

## Notes for the verifier

* Reproduce: `hrun econz light 300 tests/test_hollow_background.py`, `... tests/test_hollow_econz.py`,
  `... tests/test_hollow_economy.py`; numbers: `PYTHONDONTWRITEBYTECODE=1 python3 -B
  /tmp/claude-0/s/700943689241/scratchpad/factory/out/econz/probe2/bench.py` (B6-like, best of 3), `linear.py` (1..300
  devices), `settle_alone.py`, `dry.py` (the dark hive's fail and dry times at 1 / 20 / 120 / 1200 s), from the worktree;
  `out/econz/probe3/heat_land.py <worktree>` and `heat_leave.py` (deck 2's heat 120 s on at 1 / 20 / 120 s beats with a
  woman landing in / leaving a heat maker 30 s in - run against c1b59c5's economy.py they give 0.826 / 0.860 / 0.926),
  `dry_grace.py` (the cells dry inside the grace), `grace_cradle.py` (a dark deck's cradle women moved, each deck's heat).
* `background.ready` marks the beat (`LAST[hid]["turns"] = now`): only then does the cursor pass over stepped devices.
  A settle without that record (the economy suite) works no device - E1's closed-form checks are of the ledger alone.
* The window keeps its own occupancy (`self.occ`, never the settle's dict): each landing still ahead out of its new
  place and back in its old one (`_set_occ`); every device an event touches is read again (`_rewant`), the heat target
  only when a heat maker or consumer is among them; after the dark decks' moves every device.  The settle reads the
  occupancy again after the window whenever anyone came or went (`win.flows`).  The heat target uses the flow line as
  the beat began (its tau 30 s) and the sabotage holds as at the beat's end (a hold ending mid-beat is not an event).
* Residue (not changed, rare): a release or a dark deck's let-go within a beat goes by the devices' records as they
  stand after `ready()` landed the beat's moves - a woman whose landing is still ahead of the release's clock time is
  let go from her new place (at 1 s beats she would still be in her old one).  Draws, the heat target and RELEASE's
  order count her where she is at each time.
* The stand-in hive (WP-17's) is all v1 kinds plus stand-ins: real large v2 hives should be re-measured at Z3.
* (repair) The window's band timeline (`btl`) and `busy_hours` are what the stocks' demand reads; the heat target's
  consumers are kept device by device (`hneed`) and re-read only when an event touches them; `held_band` is the band a
  window starts from (SHED kept while the bank is under `DIM_BACK`).

## For the coordinator (routing)

* **WP-30**: beat v2 hives by `background.due()` - the remote tier is 120 s now; send `economy.levels_msg` (it carries
  `belt` now: the browser's belts can read it - CLIENT/WP-25/26).
* **WP-21**: the v1 frame banks its gem's cell straight into `hive["lumen"]` (not `economy.put`), so its cells are not
  in eco stats "made"; `economy.stepped` makes it a stepped device (row makes lumen, no tray).
* **WP-22**: `economy.needs` counts goods in transit now (`_pipe`).
* **Z3**: the settle's 0.94 ms against 0.4 (deviation 1); re-measure B6 on real large v2 hives with the 33 kinds live.
* (repair) **WP-22 / Z3**: the ledger window's releases and dark-deck moves do their record I/O at their clock times,
  outside background.io's per-beat cap (economy's rule; B3's XFAIL names it) - accept as a recorded exception or
  budget it.
* (repair) **WP-21 / WP-30**: `economy.put` / `cap_of` outside a scope still check the kept table in one O(N) pass
  (~30 us at 600 devices): a device-set generation bumped by Devices.make / remove / a record replaced, or the world's
  device round held in `economy.scope(hive)`, makes it O(1).  WP-30: call `economy.forget()` when a world is unloaded
  (the kept tables of dropped hives also go by themselves at the next build).
* (repair) **WP-23**: a Keeper carrying a "dark" `pen:<id>` order to a full pen picks the nearest pen with room - prefer
  a lit deck's (`economy._lit_pen`).
* (second repair) **WP-17 / WP-30**: at a world's unload clear background's per-hive tables (`_IOQ`, `_BUD`, `_ORD`,
  `LAST`) together with `economy.forget()` - they hold every hive record beat2 has beaten, so a dropped world's hives
  stay in memory until then (economy's prune only frees hives nothing else holds).
* (second repair) **WP-21**: `economy.made(H, hive, dev, res, h)` from a kind's `work()` reads the power factor as the
  ledger stands when the device is worked (after the ledger in a long beat); give made() the span's clock time (a `t`
  argument) and read the ledger window's power timeline (`_Window.ptl` / `work_hours`) when the v2 kinds put through it.
* (second repair) **Coordinator**: deviation 10 (the SHED hysteresis at 0.32) and deviation 8 (B6's far mean bound 8 and
  the remote line) still need your acceptance as recorded deviations.  **WP-21 / WP-23**: the cocoon holds without power and is neither care nor
  comfort - its woman stays on a dark deck (its shell's warmth); decide whether a dark deck's cocoon should let her go.

## Heavy runs after the repair

| command | result |
|---|---|
| `hrun econz heavy 1800 tests/test_hollow.py` on 6c386c6 | rc 1: 1 FAIL - "a captive loose on deck 3 makes for the gate and, the seal-doors shut, pounds on the first one between" (she stood 3.1 m from the door, the first door named None) - a known intermittent of the escape route (WP-02's runs, wp08-v, WP-14's verdict: run 1 FAIL, runs 2-3 ALL OK); no power event in that run's log, and no economy code on that path |
| `hrun econz heavy 1800 tests/test_hollow.py` on d112e0c (the final tree) | rc 0, **ALL OK in 155 s**, no Hollow errors in the log (092717_20964) |
| `hrun econz heavy 1800 tests/test_hollow_creative.py` on d112e0c | rc 0, **all checks passed (37 s)** (092957_21618) |

## Status log (kept current; containers restart)

* 03:47-04:40 the first builder (its notes kept in git history: 30be72f, 7500940).
* 06:18 resumed on bdbf2b1; baseline: economy suite 1 FAIL (E2 RELEASE), background suite 7 FAIL.
* 06:35 f8c7076 (turns in the window); 06:41 060d17d (occupant-hours, Staffing); 06:58 e09856b (heat closed form, the
  snap fix, cost, XFAILs into checks); 07:00 41f0e7e ((c) lit pens, (f)); 07:03 b4e2f57 (econz suite); 07:04 3d38484
  (docstrings).  07:05 light acceptance all rc 0; heavy suites and mutations queued on the heavy lane.
* 07:14 heavy test_hollow.py rc 0 (204 s) and test_hollow_creative.py rc 0 (158 s) on c1b59c5; mutations 20 of 23.
* 07:15-07:31 the three survivors: Z4 equivalent (guard removed), Z8 and Z22 new checks; Z22's checks found the heat
  target's landing bug - f40bf7a (fix), 8551129 (checks, B6 headroom); light acceptance all rc 0 again; 6 of 6
  targeted mutants caught.  07:31 heavy suites again on 8551129: test_hollow.py ALL OK (162 s), test_hollow_creative.py
  rc 0 (40 s); 07:39 the full mutation run 26 of 26; owncheck CLEAN (6 files); worktree clean.
* (repair) 08:08 resumed on 8551129 with the verdict; 08:10-08:20 every finding reproduced with the verifier's probes.
  08:25 96718b4 (finding 1, hysteresis; Z5); 08:31 7a98464 (finding 2, comfort wards past the reserve, orders in the
  world; Z6, sec_d3); 08:34 8f6297a (finding 3, demand over the hours worked; Z7); 08:38 620f4ed (findings 4 and 8:
  cheaper window, B6 far max 12, _TABS prune; Z1); 08:40 677f50e (findings 5-7: one-pass check, claims, I/O rule);
  e8bbf87, 6c386c6 (Z7 gel, Z1 fallback).  08:41 light acceptance all rc 0; 08:43-08:49 mutations 40 of 40;
  owncheck CLEAN.
* (repair) 08:56-08:58 A/B against 8551129 found the settle ~0.1 ms dearer: d112e0c (busy hours' quiet path, heads kept
  on the window) - back to the builder's; Z33-Z35 + Z34b rerun 4 of 4; the background suite rc 0 on the final tree.
  08:50 heavy test_hollow.py: 1 FAIL - "a captive loose on deck 3 ... pounds on the first one" (a known intermittent of
  the escape route: WP-02's runs, wp08-v, WP-14's verdict - run 1 FAIL, runs 2-3 ALL OK; no power event in the log);
  rerun queued behind the busy heavy lanes.
* (repair) 09:27-09:30 heavy on d112e0c (lane 01): test_hollow.py ALL OK in 155 s, test_hollow_creative.py all checks
  passed (37 s).  Worktree clean; owncheck CLEAN; nothing pushed.
