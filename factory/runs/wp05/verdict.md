# WP-05 verdict (adversarial verification) - FAIL

Package: WP-05 Economy core, the v2 beat, the stand-in hive, the twin harness (ECON, I-A).
Branch `fp/wp05` @ `a34f1d5` (14 commits on `factory` @ `5444a31`), verified on a fresh detached worktree
`.claude/worktrees/v-wp05`. Probes: `runs/wp05/verify/*.py`. Logs: `runs/wp05-v/logs/` (hrun package `wp05-v`).

**Verdict: FAIL.** The acceptance commands pass and the mechanical gates are clean, but five MUST findings stand:
the twin harness cannot see a death (1), a power sabotage tags only its own deck so the decks it starves read as the
hive's own droughts (2), a later effect's tag erases an earlier effect's window (3), the dark-deck move puts healthy
women into Hush Cradles ahead of free berths (4), and production kinds' heat is drawn from the care reserve (5, latent
until D2/D4, but the rule is this package's).

## What would be wrong if a corner were cut (written before running anything)

1. E1 only on ample stocks; long beats crossing bands. 2. The care reserve not really reserved (a non-care discharge,
loot, a device's lumen eat, a rule that counts non-care as care). 3. FAILED wards cold; the dark move late, to the
wrong place, or harsher. 4. Tags with the wrong grammar, too short, not covering what the effect touches;
care_critical ignoring them. 5. sabotage/take_loot raising an alarm (F-5). 6. Loot past the reserve or past its
count; NaN/negative. 7. Beat order. 8. E10 trimmed; E11 vacuous. 9. hivetwin rigged so it only catches its own
levers. 10. The tool writing inside the repository. 11. Content words; body writes; minors; >3 s.

## Mechanical gates - all clean

* owncheck `--base 5444a31 --head fp/wp05 --allow runs/wp05/allow.txt`: CLEAN (11 files, all new, all on the list);
  no `.pyc` in the diff or the worktree; no existing module changed.
* 14/14 commits carry a `gpgsig` header and end with exactly the two attribution lines.
* `git merge-tree --write-tree factory fp/wp05`: merges cleanly into the `factory` tip.

## Acceptance reruns (hrun wp05-v, from the verifier's worktree)

| command | result |
|---|---|
| `hrun wp05-v light 60 tests/test_hollow_economy.py` | rc 0, ALL OK, 95 checks, 1.5 s; deterministic (two runs identical) |
| `hrun wp05-v light 120 tests/hivetwin.py --self-test` (+ `--seed 1 2 3 9 31`) | rc 0, ALL OK every seed |
| `hrun wp05-v light 120 tools/hollow_economy.py --size small --doctrine labor --days 1 --out <scratch>` | rc 0, JSON + CSV in scratch |
| the tool, `--dt 20 --seed 11`: decline, surge, no_heart, sabotage:dynamo:jam:0.3, blackout:1, blackout:3, steady | rc 0, 0 errors each |
| regressions: test_hollow_words, _registry, _panel_math, _lines, test_hollow_safety --unit | rc 0 each |
| the builder's 9 mutations (runs/wp05/mutate.py) | 9/9 caught |
| --out refusal: relative, `.`, `..`-paths, a symlink into the repo | refused (rc 2 path) |

## Findings

### 1. MUST (boundary 4/6, the I-CARE harness) - hivetwin never reports a death
`tests/hivetwin.py`: `harm()` (line 77) reads only `hive["captives"]`; `beat2.drift_and_escapes` removes a captive
whose index says she is dead before `harm()` runs, and `compare()` skips anyone missing from the lever's run
(`if o is None: continue`, line 158); `worst` never records the bool `alive` (only floats, line 131).
Evidence (`verify/probe_twin_death.py`): a lever marking one captive dead out of the world (as the game's records do)
-> `victim in lever end: False`, no `alive` entry - "MISSED"; a death in the world with the index written as
`npcs._death` writes it -> no entry for her at all. In the stand-in an in-world death is seen only because the
stand-in's `NPCs._death` does not write the index the way the game's does.
Fix: compare over every captive id seen at the window's start (base or lever); a woman alive in the base and dead (index
`alive` False) or gone without an escape/free in the lever's run is `alive: True -> False`; make `alive` sticky in
`worst`; add a self-test lever that kills one captive out of the world and one in it, and require both caught.

### 2. MUST (audit F1(1), F1(a)'s chain) - a power maker's sabotage tags only its own deck
`economy._what_for` (line 1936) tags `deck:<the device's deck>` and skips `power` (line 1942), but the trunk feeds every
deck. Stopping/jamming the Galvanic String (`open` -> `stop`), the Dynamo (`jam`) or any power maker starves decks 1
and 2 into RELEASE/FAILED, and `care_critical()` lists them as the hive's own droughts while the player's stop stands.
Evidence (`verify/probe_f1_tags.py`): tags `['deck:3']`; with the generator still stopped,
`care_critical` = `{'deck:1': 14.0 gh, 'deck:2': 14.5 gh}` (bands release/release). After the restart the deck tags
lapse in 0.5 gh while a deck it darkened is still dark (part B).
Fix: an effect on a kind that makes `power` (and on the trunk's own lines: brine, charge) tags `deck:1..3` (+
`line:power`); a deck tag lasts while that deck is below the band it had when the effect began, or dark until its
black start (audit F1(5): "until the black start"). Add the case to the F1 section of the suite.

### 3. MUST (audit F1(1)) - a later effect's tag erases an earlier effect's window
`economy.tag()` (line 1811) keeps one `{dev, eff, until}` per `what`: a second effect on the same thing replaces `dev`
and `eff`, so `_refresh_tags` no longer extends it for the first effect's still-stopped/jammed/broken device. Every
effect writes `deck:<d>`, so any second sabotage on a deck does this.
Evidence (`verify/probe_tag_merge.py`): jam the Dynamo (until an unjam), then `lockout:0.2` on the loom (same deck);
3 gh later the dynamo is still jammed (`running=False`) and `tagged(hive, "deck:3")` is `None`. The same happened in the
save/reload probe.
Fix: keep every contributing effect under the tag (a list of `{dev, eff, until, lvl}`); the tag lives while any of them
does; `tagged()` returns the merged view.

### 4. MUST (D3 + F1(2), boundary 6 indirectly) - the dark-deck move puts healthy women in Hush Cradles first
`economy._ward_kinds()` (line 1664) lists `recovery_for(None, 2)` before `store_kinds(2)`, and `dark_moves` (line 1743)
uses the recovery list for anyone already in a recovery kind - the berth is one. So a woman taken out of a stasis berth
on a dark deck goes into a Hush Cradle while a berth on a lit deck is free, and her `hush` climbs.
Evidence (`verify/probe_dark_dest.py`): deck 1 dark; `e1_0`, `e1_1` go berth -> cradle, hush 0.000 -> 0.104 in 2.6 gh,
while `h1:berth:104` and `:105` on lit deck 2 stay free; the package's own twin harness reports `end:hush` and
`worst:hush` for both. The suite's own D3 case enshrines it (`['cradle@2', 'cradle@2', 'berth@3']`). D3 and ECONOMY 3.4
say "the other decks' wards" (stores), not recovery places, which the recovery reserve keeps for those who need them.
Fix: the same kind first (berth -> berth), then `store_kinds`, then pens; a recovery kind only for a woman who is
failing or whose current place is that same recovery kind; change the D3 case to require it.

### 5. MUST (D3: only care may draw the reserve; latent until D2/D4) - `_comfort()` reads production heat as care
`economy._comfort` (line 323): `heat > 0 and "heat" not in mult`. R2's Orrery (heat 0.01) and Bellows (0.005) - blood-line
production, not in 2.6's comfort list - and the Arbour's resin cure (2.6: a heat_f growth consumer) all qualify. In cold
halls their heat becomes care: care-first power, counted in the reserve, and drawn from every cell including the
reserve.
Evidence (`verify/probe_comfort.py`, R2's rows; the suite's own `sx_orrery` stand-in has exactly this row): with the
cells at the reserve, one cold gh spends 0.5 cells on "care", 0.3 of them on the orrery's and the bellows' lamps.
Fix: an explicit comfort set from 2.6/R2 (shelfward, orchard, somnarium, consoler, lavage, cradle, vigil) or a
KindSpec `comfort` field (coordinate with WP-03/WP-31); a test that the orrery/bellows rows are not comfort.

### 6. SHOULD (2.5 RELEASE, the gentler reading) - the doctrine shift lifts shed-4 WANTS kinds out of RELEASE
`eff_shed` (line 320) adds 1 for WANTS kinds and `_release_one` (line 1132) skips `es > 4`, so a labour line of a labor
hive, the Lung/Heart of a choir hive or the Throatways of a transport hive are never let go in RELEASE - their women keep
working through the brown-out until the deck fails. 2.5 applies "the doctrine's adjustment" to SHED and says WANTS kinds
"shed last within their band".
Evidence (`verify/probe_wants_release.py`): a shed-4 stair-like kind wanted by labor, deck 3 in RELEASE: 6 beats, its
two women held (labor); the same device in a harvest hive lets them go on the second beat.
Fix: in RELEASE use the kind's own shed for eligibility (<= 4) and the WANTS shift only to order within the band.

### 7. SHOULD (bug, breaks at MG1) - the tool cannot read build_hive2's plan
`tools/hollow_economy.py` `plan_for` (line 56) converts with `json.dumps(plan, default=...)`; build_hive2's plan has
tuple-keyed dicts (`columns`, `tiles`), so the dump raises TypeError. `plan_for` prefers build_hive2 whenever it imports,
so after MG1 every run - the acceptance command included - crashes.
Evidence (`verify/regen_plan.py` on factory-gen `acfa351` and on its tip `3f92fb7`, read-only):
"the tool's conversion FAILS: TypeError keys must be str ... not tuple".
Fix: keep only the keys the stand-in reads (devices, pens, vaults, gullet, decks, size, doctrine, seed, capacity), as
the fixture's trimming did, or stringify keys recursively.

### 8. minor - `needs()`'s day is six hours off
`economy.needs` (line 1583): `hour = (t / GAME_HOUR) % 24`, but `sim/clock.py` starts day 0 at 06:00
(`hour = ((t / 1200 + 0.25) % 1) x 24`). The torque need's "by day (06-22 h)" runs 12:00-04:00 game time.
Fix: `(t / GAME_HOUR + 6) % 24` (or the clock's own `hour`).

### 9. minor - effect windows and undo paths of the grammar
* `shift_cut` (line 2072) has no undo in the API (integration 3.9: "restart at the Somnarium"; `resume(dev)` never clears
  `eco["shift"]["cut"]`), and its tag lapses after 24 gh while the cut stands.
* `line_zero:<stored line>:0` ("emptied now, refilled by production") tags a fixed 1.5 gh (line 2026), not until the
  line is back (keep a `lvl` as `stock_spoil` does).
* `line_zero:calm@deck:0` (CONTROLS 8.1 / integration 2.2, the Murmur's `cut`: "until service mends the vein") sets an
  instantaneous line once (line 2019): no lasting effect; `line_zero:mainspring@dev:0` (the Shelf Ward's `bl_pawl`)
  records a hold but never empties `st.w`.
* `line_zero:water:0` / `:h` empty or hold the cisterns at 0, the drinking reserve included (CONTROLS 3.5 relies on it).
  No design verb names it today; hold water at `WATER_RESERVE x cap` instead.

### 10. NIT - E10's embedded table drops three eats of integration 2.3
The carousel's power, the thorn's water (0.02) and the throatway's idle power. Neither changes the proof's outcome.

## Notes for the coordinator (not findings)

* The lumen cap (40 + 20 a String) is never checked against `care_reserve()` (6 gh of care load / 0.05). The small
  fixture fits (~42 cells full vs 60); a large hive may not. Worth a harness check (WP-29/Z1).
* `dark_moves` takes a dark deck 3's walkers to the wards after 0.25 gh when a ward is free, so "the wheel's own climb"
  mostly turns into a black start in the full beat; E2 tests the climb with the settle alone. D3 should win; say so in
  the docs.
* Until WP-22, `beat2` calls the v1 Cantor, which staffs the wheel (a dark deck's too) when `hive["power"] < 0.95` - the
  F1(a) chain the twin self-test demonstrates. Known and handed over (report note), but WP-22 must read the tags.
* Creative mode: the attribution tags carry `by` = the player; WP-22/23 must never use `by` as a perception (F-6).
* hivetwin's exposure counts only non-recovery distressing kinds (the berth and cradle are distressing and recovery), so
  moving a penned woman into a berth adds no held hours or exposure there (until WP-21's `exposure()`).
* `refuse_inside` refuses the tool's own checkout only: run from a worktree it would accept the main checkout.
* `needs()` has no calm[d], light or knowledge terms of 5.2 yet (their inputs come from WP-22/24).

## Checked and sound

Beat order (2.4) and per-step guards; v1 hives untouched (E11 pin, refusals, v1 readers); F-5 (no alarm path in
economy.py); no body writes; F-7 `deck_index` on junk; the record (1.3) and a JSON save/reload mid-session
(`verify/probe_reload.py`); NaN/inf/junk across the whole API with the record staying finite JSON
(`verify/probe_junk.py`); loot: lumen at and half a cell above the reserve refused, counts never past the verb's,
gel/salt/haem above their reserves and never under a debt, drip flasks; care first in power and stocks, debts paid
first; the dark deck's care from the cells; black start; the stored/instantaneous lines' closed forms; settle 2.5 ms on
240 devices/110 held (5.6 ms at dtc 1200); the content words in every new file (the words suite's lists over tests/ and
tools/ too: only `sex="f"` attributes, "dead ends", a stand-in `strip_record` name); adults only (fill ages 19-48;
dark moves through put_record's target_ok); the fixture is a trimmed build_hive2 output (121 devices match).
