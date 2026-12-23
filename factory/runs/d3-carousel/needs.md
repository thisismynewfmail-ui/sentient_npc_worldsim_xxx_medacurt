# needs.md - WP-D3.1 carousel (reproduced on factory-next 66dabc8 unless it says otherwise)

## For everyone
1. **A live kind's row is rewritten by the panel engine**: `panel.py:1235-1238` puts the compiled classes and effects (dial, override, ov_open, ov_push) into `kindspec.SPECS[kind]`. The registry suite compares
   its own process's `dump()` with `tools/dump_kindspec.py`'s fresh one, so "dump_kindspec.py --out ... equal to dump()" is red as soon as any v2 kind is live. Seen with carousel live (the only difference is those verbs).
   Fix: the engine keeps its compiled copy beside the row, or the test takes its dump before `panel` compiles.
2. `tests/test_hollow_minds2.py` "no factory kind is live yet" is red for every live kind (LESSONS 43).
3. **The load at the start of a kind whose dials only go down is 1.00 "at the limit"**, and each place on the slot map reads CRITICAL (`panel.py` slot tone = `PM.band("load", ...)`). For the carousel the formula is
   CONTROLS 4.1.1's ((lancet/5 + horn + grip + bell) / 4), so every healthy woman in a gentle hour is shown red. A player cannot tell her from one who fails.
   Fix (kits / panel): the slot tone from her vitals, or load bands scaled per kind. Not touched here: panel_math is shared.
4. A division by the machine's own rate is met at rate 0 by a locked or halted machine through rounding; only the fuzz found ours (`controls_fuzz --unit --kinds <key>` with FUZZ_SEED 1..7 is cheap: run several seeds).

## Tests (their owners')
5. `test_hollow_factory_client.py` N-5b: `server_geometry` works `ax` out as the centroid of the seats and never gives the spec's `wheel`. The server's own `Devices.geometry` gives the carousel ax [0, 0, 0] (asserted by
   `test_hollow_framework2.py:404`); the client test's 0.32 (the plate's height) moves the model. Fix: take `g` from `Devices.geometry` with the spec, or exclude kinds with a `wheel`.
6. `test_hollow_controls_fuzz.py` S4: `economy` has no `_fail`. F-8 needs tk_lab and tk_ward, which `--kinds` leaves out.
7. `test_hollow_factory_client.py` imports poses.js but not poses_all.js, so a live kind's pose reads "not in HOLD_KINDS" (with `await import(JS + "/hollow/poses_all.js")` after line 182 the line for carousel goes away). `test_hollow_framework2.py`: "a stand-in kind's bodies" finds 0 bodies, on factory-next 66dabc8 without this package too.
8. `tests/test_hollow_kind.py` (fp/wp31r 7f61f73): its docstring names `--world`, its parser does not have it, so no real-session run of this kind was possible.

## Economy
9. Nothing consumes the study `reflex` yet (the bell teaches it).
10. G4: `hollow.takeable` is not in the game yet: the runner skips the rule of who may never be taken.
