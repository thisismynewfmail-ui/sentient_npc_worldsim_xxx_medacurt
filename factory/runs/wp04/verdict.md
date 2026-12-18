# WP-04 verifier verdict: FAIL (two minor findings, no bugs, no boundary findings)

Verified fp/wp04 = 4c4c90b (base 2ace123; factory tip e814499) on a fresh detached worktree, plus a scratch copy of factory + the three files.

## Findings
1. minor (parity on junk input): `glyph_parts(-0.0)` gives Python (0, 0, 0) but JS [-0, -0, -0]. This breaks the binding rule that the twins agree bit for bit on junk input. The suite's `same` tells 0.0 from -0.0, but the suite never sends -0.0 to glyph_parts. A -0.0 can reach the client, because Python's json.dumps writes -0.0 as "-0.0". Evidence: runs/wp04/verify/fuzz.py (seed 7) and runs/wp04/verify/one.py. Fix: in panelMath.glyphParts, normalise with `const f = z(num(t))` (or return `[... ].map(z)`); add -0.0 to the glyph_parts cases.
2. minor (test coverage): no check ties any kind's load formula to CONTROLS 4.x. If the same wrong change is made in both twins, all 49 checks still pass. The suite only proves parity and properties (monotone dials, care flags, NO_EXPOSURE). Three such changes, each made in both twins on a scratch copy, all passed:
   - the Reckoning Lattice divisor head/0.4 changed to head/0.8;
   - INMOST_S changed from 12 to 24 game hours;
   - the Carousel's lancet/5 changed to lancet/4.
   The plan makes these formulas the one source that device packages read and never edit, and closers will change them later, so they need pinning. Fix: add a table of known values, one or two points per kind taken from CONTROLS 4.x. Example: lattice {head: 0.2, energy: 1} -> 0.5; inmost held_for 6 gh -> 0.5; carousel at the floors -> (0.2 + 0.4 + 0.4 + 0.2)/4 = 0.3. Check load() against the table in Python; parity already carries the result to JS.

## Checked and found right
- Coverage: 41 proj_<kind> plus NO_EXPOSURE (tally, censer, carillon, vine, skinvat, rest, nexus) = 47. The 12 kinds the coordinator named are each covered, by a projection or by a NO_EXPOSURE entry.
- Every load formula, read by hand against CONTROLS 4.1-4.4:
  - the Lung follows F5: no `paced` and no pacing input;
  - the Memory Loom's dial is `filaments` (D-6);
  - the Lavage's player cap is 0.89 (F-8);
  - the shunted cell matches ECONOMY 2.5.1.
- Every dial in controls.json: the IN default is the hive's setting, the range is [limit, setting], and moving toward the limit never raises the load (verify/dials.py).
- My own Node parity fuzz: 33,600 cases over every kind, with prototype keys and junk for both the kind and x. load, proj and every proj_<kind>, the rates, locks, dials and presets: 0 differ. The only other differences come from junk *bounds or defaults* passed to the clamp and num primitives. The callers always pass constants there, so these are not findings.
- Suite: 1.7-2 s, all passed, both on the branch and on factory + the three files; prints the skip line without Node.
- test_hollow_words (0 failures), test_compat and test_hollow_devices pass on factory + the three files. merge-tree is clean.
- owncheck CLEAN (3 files, no .pyc). All 5 commits are signed and carry the attribution lines.
- panel_math.py imports only math and re; the JS file imports nothing. No model names.
- Content boundaries: no sexual or reproductive words, no clothing words, no harm verbs in the three files. "strip" appears only as str.strip; "damp" is the Ganglion's damping dial from CONTROLS, not the Lavage.
