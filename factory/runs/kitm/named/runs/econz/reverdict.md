# WP-ECONZ - second adversarial verification (re-verdict) of the repair

**Verdict: FAIL** - findings 1, 2, 4, 5, 6 and 7 are fixed (or documented and routed as the first verifier allowed);
finding 3 is fixed on the consumption side only (its production side - the settle's own makes of the stored lines and
of the cisterns' water - still integrates the end-of-beat occupancy and power factor over the whole beat, neither fixed
nor named as a residue); finding 8's `_prune` is over-eager (a live hive held once loses its kept table) and frees
nothing in the world; three of the repair's new rules are guarded by no check.

Re-verifier: neither builder, first verifier nor repairer.  Worktree `.claude/worktrees/rv-econz` (detached at
`fp/econz` d112e0c) and `.claude/worktrees/rv-econz-pre` (8551129, the tree the first verifier judged) for A/B; both
removed at the end, nothing committed.  Probes: `runs/econz/reverify/` (copies of
`out/econz-rv/`); logs `runs/econz-rv/logs/`.

## Mechanical

* The 8 repair commits (96718b4, 7a98464, 8f6297a, 620f4ed, 677f50e, e8bbf87, 6c386c6, d112e0c) read in full: each
  signed (`gpgsig` 1), each ending with the two attribution lines.
* `owncheck.py --repo rv-econz --base 380301b --head fp/econz --allow runs/econz/allow.txt`: CLEAN (6 files, all in
  allow.txt); `hollowstand.py` / `hivetwin.py` untouched; worktree clean, no `.pyc`; `factory` (380301b) is an ancestor
  of `fp/econz`.
* New strings: docstrings and dict keys only (no player-facing text); nothing sexual or reproductive, no model names.

## The first verifier's findings, one by one

| # | finding | re-verified | state |
|---|---|---|---|
| 1 | SHED/DIM band chatter | p1_zeno: 2.0 / 2.2 / 3.0 events a beat at 1 / 20 / 120 s, 0 notes, banks 0.3043-0.3044 (was 1102 / 1002 / 2002, 66 notes); p1d (B6's stand-in pinned at the boundary): 2.1 events a beat, 2.3 ms mean, 0 notes. Attacked from the side of finding 3 (`q_cycle_eat.py`: Z5's hive with one knitter a salt eater, 12 gh): the same five band changes at 18.87-18.88, 198.9-199.05, 274.4-274.5, 454.4-454.7 s at beats of 1, 20, 120 s **and one 600 s step**, the eater's salt equal to its DIM hours at every size (10.189 / 10.195 / 10.195 / 10.195), no guard note. Read: no other band changes what a deck draws (`_Window._x`: DIM only scales `power_factor`, not the draw; RELEASE's releases only lower it); `held_band` reads the saved band (a save keeps it). My mutant R5 (DIM_BACK 0.3001) is caught by Z5. | **fixed** (hysteresis = deviation 10, for the coordinator) |
| 2 | a spring-held comfort ward kept its women on a cold dark deck past the reserve | p2: the ward's 4 women in lit pens at 20 s, 120 s and one-day steps (the berth's and cradle's too); p8: the woman in the world has her `pen:<id>` order (why dark, prio 3) at the dry time at 20 and 120 s. `Devices.release(n, "power")` works for any held woman (no needs_power test), and `pen:<id>` orders are consumed by `alien_mind` / `alien_actions`. sec_d3 now asserts no care or comfort woman left. My mutant R6 (the dark decks' pass ignoring `fed` for comfort kinds) is caught by Z6. The cocoon keeps its woman (growth kind, `body.warmth` 1.2): routed by the repairer, not a finding. | **fixed** (but see finding C: three of its new rules unguarded) |
| 3 | the stocks' demand, the care draws and the lines read the end-of-beat occupancy over the whole beat | consumption side fixed: p3 2.46 / 2.46 / 2.46 salt (was 2.52 / 3.6 / 7.2); Z7; the composition probe's eater above. **Production side not fixed** - see finding A. | **partly fixed** |
| 4 | B6 bounds loosened | B6 far 4.38 / 6.56 and 4.37 / 6.61 ms (<= 8 / <= 12, 9.6's own max), remote 8.61 / 8.83 and 9.02 / 9.30 (<= 16 / <= 24, and less CPU a game hour than far), near 1.97 / 4.99 and 1.57 / 3.58 in two runs at a load of 2-3.5; the far mean bound (8, trunk 6) and the remote line are recorded as deviation 8 for the coordinator - the route the first verifier allowed. | **fixed / recorded** |
| 5 | the window's record I/O outside the per-beat cap | written rule in economy's docstring, named in B3's expected failure (WP-21 / WP-22 / Z3); p4 unchanged ((12, 12) in one long beat, total (12, 12) at every size). | **documented and routed** |
| 6 | one-day claims | the window docstring, `background.EVERY`'s comment, the module docstring and doc_delta 1b now say 20 s and 120 s beats match the near beat and a one-day step approximates the power timeline. | **fixed** |
| 7 | put / cap_of O(N) outside a scope | p5 outside a scope put 8.0 / 11.7 / 17.1 / 25.3 / 41.5 us at 31 / 101 / 238 / 401 / 601 devices (the first verifier: 6.3 ... 73.9), inside 2.5-4.2 flat. `_Tab.same` read: identity in dict order, then (kind, deck) pairs in one C pass, the loop when a record lacks a key - no stale path found (a record replaced, moved, re-ordered, a kind or deck changed: rebuilt). O(1) needs devices.py / the world's tick round: routed to WP-21 / WP-30. | **improved, routed** |
| 8 | `_TABS` kept dropped hives alive | p9 (hives settled alone): 1 table left, 2.9 MB (was 8, 8.9 MB); `forget()` empties it. But see finding B. | **partly fixed** |

Not findings, checked: v1 hives untouched (test_hive_v1_pin rc 0, `beat2.run` / `settle` refuse a v1 hive); the
`_head_hours` cache on the window keyed on (occ, h, flows) cannot go stale within one settle; `busy_hours`'s quiet path
equals the general one when nobody came or went and the band stood; the hysteresis does not reach RELEASE / FAILED
(UNFAIL already has its own 0.05 / 0.1 margin).

## Findings

### A (bug) - finding 3 is fixed on the consumption side only: the settle's own production of the stored lines and the cisterns' water still integrates the end-of-beat occupancy and power factor over the whole beat

`lines_settle`'s stored lines (`sap`, `pneuma`, `charge`, `brine`: `m = out(line)`, `out()` = `workers(..., occ) x
rate(hive, dev)` with `occ` read as the window ends, then `L[line] += (m - used) x h`) and `_water`'s inflow (`inflow +=
r x workers(..., occ) x rate(hive, dev) x h`) still charge a maker with whoever holds it at the beat's end for the whole
beat, at the power factor (band) the beat ends with.  The repair weighted only the uses (`_demand`, the gel, the
drinking water, the processes' water, the held's sap); its documented residue names only the instantaneous lines
(torque, rhythm, flow, nerve, calm - transients), not these accumulating makes; report.md deviation 11 even says "The
stocks, the gel, the water and the held's sap are over each woman's hours".  The first verifier's finding 3 named
`_water` and `lines_settle`.  Latent with today's live kinds, live with wave D1's Choir Lung (pneuma +0.042 a pacer,
ECONOMY 2.2 / 8.x), the Yoke's water and the Ignition's charge - against "one set of rules at every tier".

Evidence (`runs/econz/reverify/q_make_landing.py`, stand-in makers, a woman moved by `background.move` with her ETA
199 s on, 240 clock s): charge made 0.42 / 0.60 / 1.20, sap 0.42 / 0.60 / 1.20, water 4.2 / 6.0 / 12.0 at beats of 1 /
20 / 120 s (expected 0.41 / 0.41 / 4.1 at every size).  The band side: a powered shed-1 charge maker whose deck falls
into SHED 30 s in makes 0.152 / 0.101 / **0.0** at 1 / 20 / 120 s (the 120 s beat applies the end's SHED to all of it).
(`_adapt`'s per-head make likewise reads `rate()` - the care fed fraction for the cradle - as the beat ends.)

Fix: weigh each maker in `out()` for the stored lines and in `_water`'s inflow by `win.busy_hours(dev_id, deck, n_end,
shed_idle, idles)` (per-head factor `workers / n_end` x the non-power part of the rate), as `_demand` does; or name it
as a residue in lines_settle, report.md and doc_delta with its size (it accumulates - it is not a transient).  Add an
econz check: a maker of a stored line and a water maker whose woman lands mid-beat, and a powered maker whose deck
crosses into SHED mid-beat - the same made at 1 / 20 / 120 s.

### B (minor) - `economy._prune`'s refcount test is off by one: a live hive held once loses its kept table, and in the world (beat2) the prune frees nothing

`_prune` drops an entry when `sys.getrefcount(hive) <= 3`, its docstring counting "the cache's entry, this loop's name
and the call's argument".  On this machine's CPython 3.13 a hive held only by the cache reads **2** (the entry tuple and
getrefcount's argument; the loop's name binds the tuple, not the hive), so a hive held by exactly one outside reference
- the way `manager.hives` holds every hive, and `Logistics.step` iterates `H.hives.values()` without a list - reads 3
and is treated as dropped.

Evidence: `q_prune2.py` (two stand-in hives held only by `H.hives`, read alternately outside a scope): every read prunes
the other hive's table; `q_prune3.py` (two 79-device hives, alternating `ECO.put`): 600 table builds in 600 puts, 152 us
a put on d112e0c against 0 builds and 10.3 us on 8551129.  Once a hive has been beaten by `beat2.run`, background's
`_IOQ` and `_BUD` (keyed by hive id, holding the record) add two references, so the world's beaten hives are never
pruned - and, dropped, never freed: `q_tabs_beaten.py` - 4 of 4 dropped hives freed when they were only settled, **0 of
4** when beaten as a world beats them (`_IOQ` 4, `_BUD` 4, `_TABS` 5; 8551129: 0 and 0).  Econz Z1's "held" hive has two
outside references (a local and `H.hives`), and my mutant R4 (`<= 2`, the right count) stays green: the check cannot
tell the threshold.  The routing "WP-30: call economy.forget() when a world is unloaded" misses background's tables.

Fix: compare with the cache-only count measured once at import (a probe object put in a tuple: 2 here), or key the
kept tables on a weak reference (a `weakref.finalize` on the hive's devices dict); add a Z1 case with a hive held by one
reference only (as `manager.hives` holds it) whose table must survive another hive's build; route background's `_IOQ` /
`_BUD` clean-up together with `forget()` (WP-30 / WP-17).

### C (minor) - three of the repair's new rules are guarded by no check (mutations not caught)

`runs/econz/reverify/rv_mutate.py` (scratch copies; the econz, economy and background suites; `mut_results.txt`):

* R1 - the care kinds' let-go at the dry time gives the woman in the world no order (`let_go(order=True)` ignored):
  **not caught** (the dark decks' pass orders her later, at the grace's end - the repair's "order at the dry time" is
  shown by its probe p8 only);
* R2 - `let_out_cold` lets out every unpowered holder, not only comfort kinds (the cocoon's woman too): **not caught** -
  nothing pins that a non-comfort unpowered holder keeps its woman past the reserve;
* R3 - `_pen_order` without `full_ok` (every lit pen full: no order for the woman in the world): **not caught**.

(R4 above stays green by design; R5 and R6 are caught.)

Fix: econz checks for each - a care kind's woman in the world whose deck's cells run dry inside the grace has her lit-
pen order at the dry time; past the reserve on a cold dark deck a cocoon keeps its woman while the spring-held ward lets
go; every lit pen full, the woman in the world is still ordered to the emptiest lit pen.

## Acceptance (through hrun, econz-rv; logs in runs/econz-rv/logs/)

| command | result |
|---|---|
| tests/test_hollow_background.py | rc 0, ALL OK, 15 s and 18 s (< 20), 1 XFAIL (B3: WP-21 / WP-22, the window's I/O named); B6 numbers in the table above |
| tests/test_hollow_economy.py | rc 0, ALL OK, 2 s |
| tests/test_hollow_econz.py | rc 0, ALL OK, 2 s |
| tests/hivetwin.py --self-test | rc 0 |
| tests/test_hollow_logistics.py | rc 0 |
| tests/test_hollow_safety.py --unit | rc 0 |
| tests/test_hive_v1_pin.py | rc 0 |
| tests/test_hollow_cantor2.py | rc 0 in 3 of 5 runs on the branch; A12 (the allocator's decision time on the model, 3.0 ms) failed twice under a load of 3.5 (3.25, 3.58 ms) - alloc.py, cantor.py and the suite are byte-identical to factory, alloc.py does not import economy, and factory's runs interleaved with the branch's passed as the branch's did: a load flake, not this package's |
| tools/hollow_economy.py --size small --doctrine labor --days 1 --out out/econz-rv/eco | rc 0 |
| heavy tests/test_hollow.py (lane 01) | rc 0, ALL OK in 174 s (105 ok lines), no Hollow errors in the log |
| heavy tests/test_hollow_creative.py (lane 01) | rc 0, all checks passed (54 s) |

Mutations of my own (rv_mutate.py, mut_results.txt): R1, R2, R3 not caught (finding C); R4 not caught (the right
threshold - finding B); R5, R6 caught.

## Notes

* Known reds of other packages were not run (none touches these files).  The A12 timing in test_hollow_cantor2.py is
  the allocator's and load-sensitive (see the table).
* Findings A and C go back to the repairer (A is the remaining part of the first verifier's finding 3); B can be fixed
  here or routed to Z3 with WP-30 (forget) and WP-17 (background's _IOQ / _BUD) named.
* What B6's single-hive far-beat check measures (unchanged by the repair's commits after 620f4ed): 30 far beats of
  the 267-device stand-in, best of three, the beat thread's CPU time; 4.37-4.38 ms mean, 6.56-6.61 ms max here
  (<= 8 / <= 12).
