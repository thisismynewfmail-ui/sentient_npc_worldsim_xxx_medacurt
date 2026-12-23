# WP-04 `panel_math` twins (PANEL, I-A) - builder's report (resumed; 4th builder; repaired after the verifier's FAIL)

Branch `fp/wp04` (worktree `.claude/worktrees/fp-wp04`, base `2ace123`). Files (all new, the package's three):
`sentient/hollow/panel_math.py` (1356 lines), `web/js/hollow/panel_math.js` (933), `tests/test_hollow_panel_math.py` (1217).
The repair round (the verifier's two findings) is the last section.

## Commits (all signed; each ends with the session's attribution lines)

| sha | what |
|---|---|
| `d069ed8` | (the interrupted builder's WIP, kept) the twins and the suite, 27 projections |
| `7025acb` | every one of the 47 kinds covered: `proj_<kind>` for the 14 holding kinds without a dial, `NO_EXPOSURE` for the 7 fixtures; the review's fixes (`filaments`, `held_for`, rate defaults, the shunted cell); `LOAD_WORDS`, `VITALS`, preset limits, `LAVAGE_AIR_CAP`, `timing_glow`, `preset_name` = `str.isprintable` |
| `448c01c` | no care state or stop raises her toll (a checked property); how a kind feeds its load, stated in both headers |
| `01f3f2f` | a broken projection fails a check instead of stopping the suite |
| `4c4c90b` | room under the 5 s budget: Python's answers computed while Node runs; the Unicode check by runs |
| `839e13c` | (repair, finding 1) `glyphParts(-0)` is `[0, 0, 0]`, as Python's; the suite sends -0.0 to every function |
| `684ce35` | (repair, finding 2) every kind's load pinned to its CONTROLS 4.x line, worked by hand (`KNOWN_LOAD`, `KNOWN_PROJ`, `PROJ_KEYS`, every input pinned) |
| `6a0b5e6` | (repair, finding 2) a formula that raises fails the known-value checks instead of stopping them |

## What I found on resuming (review of `d069ed8` and the later builders' notes)

Read: `git show d069ed8`, `runs/wp04/logs/*` (the WIP's runs, a no-Node run, two JS mutation runs), and the later
builder's uncommitted review notes in `out/wp04/review/notes.md` (12 proposed fixes, none committed). Re-checked against
CONTROLS 4.0-4.4 (every kind's section read: holds, dials, verbs, exposure, "Load on her"), 2.4-2.5, 2.10, 2.12, 2.13,
2.15, 3.3, 3.4, 6.1, 6.2, 7.1; integration N-15, F-8; audit F3, F4, F5, F6; ECONOMY R4, R7, 2.5.1; the errata (factory
`docs/factory-design/design/errata.md`); decisions.md (D-5, D-6).

Kept as right (verified): the primitives (`round_d`, `num`, `c01`, `clamp`: the Stand's rules plus junk handling), every
band row of 6.2, `dia_of`, `hb_gdl`/`plt_count` (N-15), 46 of the 47 load formulas as CONTROLS writes them, the 34 dials,
`fnv1a32`/`mulberry32` and the worked examples of 2.10/2.13, the lock patterns and checks, the glyph script and the
stroke table, `clean_cos` (2.12), `FUNCS` (every `pm:` source the designs name), the parity harness.

Fixed:
1. **The gap the coordinator named**: `proj_<kind>` existed for the 27 dialed kinds only. Now 41: every kind that holds
   someone (40) and the censer (a fixture with a dial). The 7 kinds CONTROLS says hold nobody are `NO_EXPOSURE`
   (`tally`, `censer`, `carillon`, `vine`, `skinvat`, `rest`, `nexus`), each with its reason; their load is 0 on every
   input, the suite proves the set equals the zero-place kinds and that every kind is in `PROJ_KINDS` or `NO_EXPOSURE`.
   A no-dial holding kind's projection is its toll (CONTROLS gives it nothing else to preview); the Maw's adds her
   seconds left (`left_s`, 4.4.9 "her seconds left").
2. The Memory Loom's dial input was `needles`; now `filaments` (decisions D-6, errata 4.4.6/2.2).
3. The Lung's and the Heart's loads read an input named `held_s` meaning the time held so far - the exposure
   component `held_s` is the time still to hold her (3.4), so a kind passing that would see her toll fall over the
   session. Renamed `held_for`; the suite forbids `held_s` as an input.
4. Rates defaulted to 0 for three kinds (Galvanic `drain`, Spark Gallery `field`, Palate home `hush`), so a missing or
   junk rate showed "Idle"; every rate now defaults to the hive's own (relative 1; the Organ's hoarseness 0.06 a game hour
   = v1 `dev_organ.HOARSE_H`, the Lexicon's and Murmur's 0.08 = ECONOMY R4, the Consoler's hush 0.02), checked.
5. `galvanic_power` zeroed the whole string for a cell of quality 0; such a cell has shunted itself (strain 0.7,
   ECONOMY 2.5.1: "n - 1, the string runs on"), so it is left out.
6. `preset_name` let interior non-ASCII spaces (U+00A0, U+3000, ...) and 13 format characters (U+0600-0605, U+061C,
   U+06DD, U+070F, U+0890-0891, U+08E2, U+180E, U+110BD, ...) through, where the Stand's own Python rule
   (`str.isprintable`) refuses them. Now one explicit table in both languages; the suite checks it against
   `str.isprintable` on all 139 769 assigned code points it refuses (Unicode 15.1), and that nothing printable is refused.

Added (named by the designs, or needed to keep a contract): `LOAD_WORDS` (6.2), `VITALS` (2.4 / N-15: every row has a
band), `PRESET_KIND_MAX` 8 / `PRESET_ALL_MAX` 64 (2.12), `LAVAGE_AIR_CAP` 0.89 (F-8), `ORGAN_HOARSE` /
`LEXICON_HOARSE` / `MURMUR_HOARSE`, and `timing_glow` (see deviations).

## Coverage: the 47 kinds

| kinds | load | projection |
|---|---|---|
| 26 holding kinds with a dial (carousel, shelfward, lavage, drover, mimic, lung, orrery, spinneret, thorn, bellows, bloom, orchard, arbour, inmost, galvanic, stepmill, galley, yoke, somnarium, ganglion, frame, cocoon, loom, memory, dynamo, echo) | CONTROLS 4.x's formula (the lung's re-derived for F5) | the toll + the dial's notes / ghost needle |
| 14 holding kinds without a dial (consoler, lexicon, ignition, lattice, murmur, palate, mindseye, mirrorhands, throatway, vigil, berth, cradle, organ, maw) | CONTROLS 4.x's formula (0 for the care kinds and the throatway) | the toll (the Maw: + `left_s`) |
| the censer (a fixture with a dial) | 0 (`NO_EXPOSURE`) | its threshold mark, `breathes` |
| 6 fixtures without a dial (tally, carillon, vine, skinvat, rest, nexus) | 0 (`NO_EXPOSURE`, no input) | `proj(kind, x)` = `{"toll": 0.0}`; no `proj_<kind>` |

## Commands and results (all through `hrun wp04 ...` from the worktree root; logs in `runs/wp04/logs/`)

| command | rc | numbers |
|---|---|---|
| `hrun wp04 light 120 tests/test_hollow_panel_math.py` (final, worktree) | 0 | 49 checks ok, 0 FAIL; parity 53 008 calls over 90 functions and tables, 0 differ (219-288 ms in Node); 17 639 projections' toll = load; NO_EXPOSURE 0 on 659 inputs; 34 dials swept; 30 care flags; 1.9-3.2 s (load average 5-6.5 on 4 cores) |
| the same on a scratch copy of `factory` (`e814499`) + the three files | 0 | all passed, 2.0 s (the Stand's junk list read from factory's `test_display_stand`: 115 values) |
| `hrun wp04 light 60 out/wp04/proto/nonode.py <wt>` (Node hidden) | 0 | prints "(Node.js not installed: the parity checks against panel_math.js are skipped)", all passed, 0.8 s |
| `hrun wp04 light 600 out/wp04/mut/mutate.py out/wp04/mut/tree` | 0 | 17 mutations on a scratch copy (11 Python, 6 JS), each caught by its own check: a missing projection, the needles dial, a format character let in (both languages), the rest niche out of NO_EXPOSURE, a fixture with a load, a broken formula, a shunted cell counted, the ring dimmest at 0.75, a care flag raising the load, the organ's rate, the lung reading `held_s`, the Maw's seconds, the ring glow drift, the consoler's default, the vigil's projection, a trim character; unmutated green |
| `hrun wp04 light 60 out/wp04/check/xcheck.py <wt> design/controls.json` | 0 | the 47 kinds in controls.json's order; slots = the suite's HOLDS; fixtures = NO_EXPOSURE = the kinds with no exposure; the 34 dials = controls.json's params (D-6's rename); every exposure component in EXPOSURE but `paced` (F5) |
| `hrun wp04 light 300 out/wp04/scan/tests/test_hollow_words.py` (factory's words suite on factory + the three files) | 0 | 0 failures; server 34 files / 18 700 strings, client 12 files |
| `hrun wp04 light 60 out/wp04/check/scan_v1.py <wt>` (`test_hollow.scan_words`) | 0 | no forbidden word in `sentient/hollow/*.py` strings |
| `hrun wp04 light 300 tests/test_compat.py` | 0 | 148 files parse with the 3.10 grammar; 3.11 and 3.12 compile and import |
| `hrun wp04 light 120 tests/test_hollow_devices.py` | 0 | ALL OK (nothing else imports panel_math: `grep -rl panel_math` finds only the three files) |
| `owncheck.py --repo <wt> --base 2ace123 --head fp/wp04 --allow runs/wp04/allow.txt` | 0 | CLEAN (3 files); no `.pyc` in the diff or the worktree |
| `git merge-tree <base> factory fp/wp04` | - | no conflict; factory touches none of the three files |

Pictures: none - the package draws nothing.

## Deviations from the plan / CONTROLS (with reasons)

1. **`proj_<kind>` for 41 kinds, not 47.** The plan says "every kind's `load(kind, x)` and `proj_<kind>`" (47); CONTROLS
   6.2 says "one `proj_<kind>` per kind with a dial" (27). Resolved as the coordinator directed: the six fixtures without
   a dial have no exposure at all, so they are named in `NO_EXPOSURE` (stated in the module, checked by the suite)
   instead of getting a function that could only return 0; `proj(kind, x)` still answers `{"toll": 0.0}` for them.
2. **The Lung's load** (F5; errata: "re-derived without them"): `held_for / 8 game hours`, x0 unmasked - the share of
   its session she has been held, as CONTROLS gives the Inmost Heart (`held time / 12 h`); ECONOMY R4 says the Lung
   raises nothing ("calm, rested") and its only exposure left is `held_s`. `ease` reaches only the rhythm line
   (`lung_rhythm`: x(0.75 + 0.25 ease), x0.9 at the floor 0.6 as ECONOMY R7 says).
3. **The Memory Loom's dial is `filaments`**, not CONTROLS 4.4.6's `needles` (decisions D-6; errata). WP-21 must name
   the v2 dial so (doc delta 5).
4. **`timing_glow` added** (not in 6.2's table): CONTROLS 2.10 draws the timing ring as `0.78 + 0.22 sin`, which with a
   sine from phase 0 is dimmest at phase 0.75 - outside the window `timing_ok` judges right (0.5 +- 0.22), while the
   lock texts say "press at its dimmest". One shared function (dimmest at 0.5, brightest at 0, a smoothstep wave of +-0.22,
   + - * / only so both languages agree) keeps the world clue, the panel and the judge together. Proposed errata row:
   doc delta 5.
5. **Load formulas that CONTROLS leaves open, settled here** (each documented in the module): the Maw's toll is the
   share of its 2 s search left (1 -> 0), then 0 ("0 after the strip; her seconds left"), with `left_s` to through
   (6 s, v1's timing); the Bellows' toll is x0 while its sleeves are stopped (the `valve` stops the draw; log "The
   sleeves stopped"); the Arbour's healer (place 1) carries no load; a Carousel with the bell muted counts the bell as 0.
6. Not taken from the earlier reviewer's list: a generic `eased` input for every kind (the kinds already carry the stop
   flag or rate that says it; stated in the headers instead), `dial_ok` (3.3's step-4 argument check is WP-11's
   `arg_check`; `dial_take` already refuses past the limit and quantises), `order_lit` (a client drawing detail for
   WP-12 and the kinds), and a committed-`controls.json` cross-check inside the suite (my branch base has no committed
   design copy; done once in scratch instead - the row above).

## Notes for the verifier and the coordinator

* The suite is the acceptance (CONTROLS 7.1's I-PARITY list in full): `round_d` on exact halves for 0-3 decimals; every
  band on a grid through its marks and junk; `dia_of`; every kind's `load` and `proj_<kind>` on a grid of every input
  (11 points over its range or its open-ended span, its edges, its default, beyond) alone and in a random context, 80
  random contexts and junk; `fnv1a32` on 500 ASCII keys (+ non-ASCII); `mulberry32`'s first 1000 values for 50 seeds,
  and both against `web/js/util.js` itself; `lock_pattern` for 204 keys; the glyph script; `clean_cos` on every field type
  with the Stand's 115 junk values; `preset_name` (with all 254 Cc/Cf/Z* characters inside a name and at its ends).
* `panel_math.py` imports `math` and `re` only, and loads nothing else of the game in a clean interpreter (checked).
* For the closer of the lexicon/murmur wave: CONTROLS divides their hoarseness by 0.06, but ECONOMY's rate is 0.08 - at
  the hive's rate their toll is pegged "At the limit". Kept literal (formula fixes are the wave closer's); a 0.08 divisor
  would read 1.0 at the hive's rate like the Organ.
* For WP-21 / D4.1: the Orrery's `proj` note source in 4.2.1 names four arguments (`p.gov, med.hb, s.ml, s.end_t`); the
  6.2 signature (and `orrery_proj`) takes `(gov, hb, ml, cap, end_t, now[, power])`: pass them all.
* For WP-11/WP-21: the engine supplies `now` (clock s) to every `pm:` source and projection that reads one
  (`orrery_proj`, `titre_curve`, `bloom_curve`, the spinneret/bellows/cocoon projections), and gives the toll widget the
  kind's values `x` so the browser can preview `proj(kind, x)` while a dial is dragged.
* For WP-12: `anchors.js` `GLYPHS` (N-14) must equal `panel_math.GLYPHS` (a client test), and every timing ring draws
  with `timingGlow`.
* For the device packages: pass `held_for` (not `held_s`), the flags the formula names (care verbs and stops; an eased
  kind sets its stop flag or reports its rates 0), and rates as the procedure has them now.
* Doc delta: `runs/wp04/doc_delta.md` (docs/hollow.md Files row and panel paragraph, docs/client.md bullet and Checks,
  docs/testing.md row, three proposed errata rows).

## Repair round: the verifier's FAIL (two minor findings), both confirmed and fixed

Verdict: `runs/wp04/verdict.md` (FAIL on two minor findings; no bug in a formula, no content-boundary finding). I checked
each finding before fixing it. Both were real. The fixes are on `fp/wp04` (three signed commits). The only change to
the twins is one line in `panel_math.js`; the rest is in the suite.

### Finding 1 - `glyph_parts(-0.0)`: (0, 0, 0) in Python, [-0, -0, -0] in JS. Confirmed; fixed (`839e13c`)

* **Confirmed.** Python reads the token with `int()`, which drops the sign. JS kept it: `Math.floor(-0 / 36)` and
  `-0 % 6` are -0. To find every leak of this kind, not just this one, I wrote `out/wp04/repair/negzero.py`. It runs
  every suite case three ways - with its zeros made -0.0, and with each numeric leaf in turn made -0.0 (up to 6 a case)
  - plus every exported function with -0.0 in each argument position. That is 179 874 calls through the suite's own
  Node runner. The only function that differed was `glyph_parts` (234 calls, all the token -0.0). `glyph_strokes`
  already agreed, because `GLYPHS.top[-0]` is `GLYPHS.top[0]`.
* **Fix.** `glyphParts` now reads the token through `z()`, like every other return in the module.
* **Proof.**
  * The suite now sends its junk list (which holds -0.0) to `glyph_parts` and `glyph_strokes`, and -0.0 in each
    argument of every function the modules export (182 calls over 85 functions).
  * On a scratch copy with the old `panel_math.js` it fails: "2 differ: glyph_parts(-0.0) -> python (0, 0, 0), js
    [-0.0, -0.0, -0.0]". With the fix it passes.
  * After the fix, `negzero.py` finds 0 differences in 180 622 calls. The verifier's own `verify/fuzz.py` (seed 7)
    shows 0 differences for `glyph_parts`.
* **Left as it is (the verifier agrees).** `clamp` and `num` given bounds or defaults that are not numbers: Python
  raises TypeError where JS coerces, and a 10**400 default reaches Node as Infinity. Callers always pass constants
  there, so these are not junk inputs.

### Finding 2 - no check tied a load formula to CONTROLS 4.x. Confirmed; fixed (`684ce35`, `6a0b5e6`)

* **Confirmed.** With the suite as it was at `4c4c90b`, the verifier's three changes, each made in both twins, all
  pass (rc 0): the lattice `head/0.4` made `/0.8`, `INMOST_S` made 24 game hours, the carousel's `lancet/5` made `/4`.
  See the "old" column of the mutation run below.
* **Fix: a table of known values in the suite.**
  * `KNOWN_LOAD`: for each of the 47 kinds, its "Load on her" line quoted from CONTROLS 4.x, with 168 values worked by
    hand. The points are chosen so that each term, divisor and stop flag of the line changes the answer somewhere, and
    each branch of a max wins outright at some point.
  * Where CONTROLS leaves a reading open, the table pins the module's documented reading and marks it "(module)": the
    muted bell, the stopped sleeves, the healer's place, the Maw. The Lung's row is the F5 re-derivation from the
    errata.
  * `KNOWN_PROJ`: 107 projection values worked by hand:
    * the Orrery's 290 ml session from 2.15 and 3.4: 5 game hours at 58 ml/h; at the governor's 0.6, 34.8 ml/h (the 35
      the gauge shows) to the same end time; sooner at her hb floor (0.25 = 11.0 g/dL) or at the session's cap; at low
      power;
    * the Spinneret's plt stop (0.35 = 195 x 10^9/L), the Bellows' 300 ml cap, the Cocoon's bone floor 0.6, the Maw's
      6 s, the eased Lung's rhythm (x0.9 at the floor 0.6);
    * the dials' notes; the Censer breathing at disquiet >= threshold (4.1.4).
  * `PROJ_KEYS`: the notes each projection gives besides the toll.
  * A fourth check: each of the 124 inputs in `IN` is moved off its default (or, for a flag, set) in at least one row,
    so no input's part in a formula is left unpinned.
  * The rows' inputs are added to the parity cases, so the parity check carries the hand-worked values to
    `panel_math.js`.
  * Every value matched the module as it stood: no formula needed changing.
  * `6a0b5e6`: these checks call the module through `py_run`, as the parity and property checks do, so a formula
    that raises is recorded as a wrong value and the later checks still run. Shown on a scratch copy with the
    lattice reading a missing input: 7 FAIL lines, the known-value check first, ending "7 FAILED".
* **Proof: 60 mutations.** `out/wp04/repair/mut/formula_mut.py` makes each change the same way in both twins (so the
  parity check cannot see it) on a `git archive` copy, then runs the suite from before the table (`4c4c90b`) and the
  suite with it (run first at `684ce35`, then again at the final `6a0b5e6`, with the same result). The 60 changes:
  * the verifier's three;
  * at least one in every load formula: a divisor, a constant, a dropped term, max made min, a stop flag ignored, a
    care kind given a load;
  * twelve in the projections: `HB_PER_UNIT`, the Orrery's and the Bellows' caps, the plt stop, the Spinneret's time
    left, the Bellows' gain while stopped, the Cocoon's floor, the Maw's through-time, the session hours from `end_t`
    alone, the Censer's threshold, the Drover's speed note, the frame's head.

  Results:
  * The new suite caught all 60 (rc 1): 48 on the load check, 12 on the projection check.
  * The old suite caught 1 of the 60: a Lavage air term over 38 C, which its dial-monotonicity property already saw.
  * Both suites pass on the unmutated tree.
  * Logs: `runs/wp04/logs/003556_22354_formula_mut.log` (at `684ce35`) and `004157_26225_formula_mut.log` (at
    `6a0b5e6`).
  * Writing the mutations found two blind spots in my first table, both now covered: the Bellows' draw ignoring power
    gave the same toll at the points I had chosen (a row at press 0.3, wave 0.6, power 0.3 was added), and the
    Censer's `>=` needed a row at the threshold itself.

### Commands and results (repair round; all through `hrun wp04 ...`, logs in `runs/wp04/logs/`)

| command | rc | numbers |
|---|---|---|
| `hrun wp04 light 120 tests/test_hollow_panel_math.py` (worktree, final `6a0b5e6`) | 0 | all passed: 53 833 parity calls over 90 functions and tables, 0 differ; 168 load values and 107 projection values worked by hand, all equal; 124 inputs pinned; 1.6 s |
| the new suite on a scratch copy with the old `panel_math.js` | 1 | 2 differ: `glyph_parts(-0.0)` (finding 1 shown failing before the fix) |
| the final suite on a scratch copy with the lattice's formula reading a missing input | 1 | 7 FAIL, "7 FAILED", no traceback |
| `hrun wp04 light 600 out/wp04/repair/negzero.py <wt>` (before / after the fix) | 0 / 0 | 179 874 calls: `glyph_parts` differs (234) / 180 622 calls: 0 differ |
| `hrun wp04 light 300 runs/wp04/verify/fuzz.py <wt> 7` (the verifier's fuzz) | 0 | `glyph_parts` 0 differ; the only differences left are the primitives' non-number bounds and defaults (above) |
| `hrun wp04 heavy 1800 out/wp04/repair/mut/formula_mut.py <tree> <old suite> <new suite>` (at `684ce35`, then at `6a0b5e6`) | 0 / 0 | 60 same-in-both-twins mutations: the new suite caught 60 (48 on the load check, 12 on the projection check), the old suite 1; unmutated green with both; 213 s / 209 s |
| `hrun wp04 light 60 out/wp04/proto/nonode.py <wt>` (Node hidden) | 0 | prints the skip line; all passed in 0.7 s |
| `hrun wp04 light 300 tests/test_compat.py` | 0 | ALL OK (3.10 grammar; 3.11 and 3.12 compile and import) |
| `hrun wp04 light 120 tests/test_hollow_devices.py` | 0 | ALL OK |
| `owncheck.py --repo <wt> --base 2ace123 --head fp/wp04 --allow runs/wp04/allow.txt` | 0 | CLEAN (3 files); no `.pyc` |
| factory's `tests/test_hollow_words.py` on `git archive factory` (`e814499`) + the three files | 0 | 0 failures |
| `tests/test_hollow_panel_math.py` on the same copy | 0 | all passed, 53 833 calls, 0 differ, 1.6 s |
| `git merge-tree --write-tree factory fp/wp04` | - | no conflict; factory touches none of the three files |

Doc delta: item 4 (the `docs/testing.md` row) now names the -0.0 check and the hand-worked values; nothing else in it
changed.

Two observations for later packages (not findings, nothing changed):
* The Orrery's `proj` note while the draw is clamped: CONTROLS' source `pm:orrery_proj(p.gov, med.hb, s.ml, s.end_t)`
  has no clamp argument, so while clamped the note still projects the draw. The toll reads 0. The Spinneret's and the
  Bellows' notes stop with `braked` and `stopped`. WP-21 or the D2 Orrery package may hide the note while clamped.
* `KNOWN_LOAD` / `KNOWN_PROJ` are now the place a formula change shows. A wave closer who changes a formula (for
  example the Lexicon's and the Murmur's /0.06, noted above) changes the twins, the parity cases and these rows together.
