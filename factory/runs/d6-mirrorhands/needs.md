# d6-mirrorhands: needs (faults in files of others; none edited)

**For everyone**
- For everyone: `Devices._power` (web/js/hollow/devices.js) never looks at `st.on`, so the shared body glow `dev.u.uGlowI` stays at 0.40 when a machine is switched off, and the devkit client check `switched off ... its lights are down` fails for any kind, the kit's demo included (loom, cradle and dynamo too). A kind can only dim its own parts.
- For everyone: `kindspec` dump test. Loading a live kind makes `panel.py:1238` add the framework's `ov_open`, `ov_push` and hive verbs to its row, so `K.dump()` in the suite differs from `tools/dump_kindspec.py`, which loads no kinds. test_hollow_registry's dump check fails for the first live v2 kind.
- For everyone: suites with fixed expectations of no live factory kind: minds2 `no factory kind is live yet`. (The registry's were corrected in d6a9bea, except the dump check above.)
- For everyone: never call a helper that returns a fraction inside frame() (`glowStep`, `c01`, `Color.lerp`, `D._raise` with a computed light): when V8 does not inline it, the number is boxed, 16 bytes a call. Write it out. Mine went from 82 to 0 bytes a frame.

**Others**
- tests/test_hollow_controls_fuzz.py:994 calls `ECO._fail`, which does not exist. Fails on bare factory-next too.
- **Palate**: the design gives its recipe +0.5 x `study.hands.cooking`; neither economy.py nor fp/d2-palate reads it. The machine does learn cooking and cranks the spool, to no effect. My panel shows no gain; add a row when it exists.
- **economy**: no rule for the fine plate at 0.1 x crafting.
- **economy**: `_stale:hands` lowers every skill at once; `ECO.learn` writes no stats.
- **devices**: a woman with exertion of 0.1 or more reaches hyperthermia in one huge step; 0.08 is what a kind can use.
- **panel gate (devkit)**: its random walks reach a two-hour spool only sometimes, so `spool never offered` comes and goes, at 20 walks too.
- **loom**: no public way to add a fault; this kind sets `flaw` on the loom.
- **med drift**: strain falls 0.2 a day centrally, against a held woman's strain (med_drift False here, as for the loom).
- test_hollow_cantor2: A6 `never below rested-lite` and `finding 4` also failed on bare factory-next at 1418ad42; 46b0af4b changed that suite and I did not run it again.
- `hand_spool` drew as a magenta stand-in in the gallery's panel (the gallery loads no item sprites); check it in the game.
- test_hollow_cantor2 A12 and the under-3-s runtime limits (cantor2, economy) fail on this machine; cantor2 fails on factory-next too, with the same fastest rounds (3.50 against 3.47 ms); economy failed on 4bf2378 too.
