# d3-shelfward: needs and findings for the coordinator

## For everyone
1. **fp/wp28 (origin/claude/bold-tesla-5qkxg2-wip/wp28) must not be merged into factory-next as it stands.** Its history contains
   merges of the owner's `main` / `the-breeder` line: commit 3fcfc27 adds sentient/sim/breeder.py, breeder_cfg.py, web/js/breeder*.js
   (a machine of forced reproduction) and rewrites tracked .pyc files. That is outside decisions.md's content boundaries 1, 2 and 5
   (nothing sexual or reproductive, neutral poses) for anything that ships with the Hollow. factory-next (f43b66c) does not contain it.
   Proposed: take only WP-28's own commits onto a clean branch from factory-next. Found while reading; nothing was changed.

   (Update: LESSONS.md of 09:50 settles it: wp28-b2 is the package. Closed.)

## Framework
2. **devices.py `lethal_step` / `_body`: one long body step can still kill by heat.** The comment says the core temperature cannot reach its lethal line
   because the halls clamp it before and after every step; the clamp after the step comes too late when a single step is several game hours long
   (Body.tick adds net * 0.0147 a game hour and `_check_death` runs inside it). Reproduction: the controls fuzz, kind shelfward, 12 walks of 30 steps, seed 1523358903
   (tests/test_hollow_controls_fuzz.py run seed of the kind): "a body died in a shelfward despite the vital floor (hyperthermia)".
   Fix proposed: pass `band=(lo, hi)` in env and clamp inside Body.tick, or run steps longer than one game hour in slices in `_body`.
3. **test_hollow_controls_fuzz.py `way_out` / `sec_prefix` / `arg_for`**: a release sequence whose step is a glyph lock's verb can never be driven (arg_for guesses
   the glyphs at random). shelfward's `out` sequence therefore starts with a step that needs no glyphs (`prise`), and the lock answers that step beside it.
4. **panel.py locks**: a lock on a slot has one pattern and one open state a device (lockrt key = device + lock id), not one a place as CONTROLS 4.1.3 reads. shelfward makes that its
   mechanism (one key bar a tier). An `on="slot"` verb is always refused on an empty place, so `jam_open` is a device verb that takes the first empty niche.
