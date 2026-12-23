# needs.md - WP-D3.1 carousel (seen on fp/d3-carousel with factory-next 4d83f02a merged, unless it says otherwise)

## For everyone
1. **The first live kind with event feelings turns the registry suite red**: `kindspec.py:958` does `from ..life.mind import EMOTIONS` while it checks a live row's `mind.events`, so "kindspec in a clean interpreter loads nothing of the
   game but its rows" fails (extra: sentient.core, core.rng, life, life.memory, life.mind). factory-next alone passes. Fix: kindspec keeps its own copy of the names, tested equal, as it does for GAME_HOUR; or the test allows them.
2. **The load of a kind whose dials only go down starts at 1.00 "at the limit"** and every place reads CRITICAL (`panel.py`: slot tone = `PM.band("load", ...)`; formula from CONTROLS 4.1.1). A healthy woman in a gentle hour is shown red (LESSONS 71).
3. **`check_fit.py` leaves her standing while a carried kind moves**: with `demo.st2.k` 1 the wheel swings through her (11 cm in the torso and hands, false). Run on a copy with the same `k` in both states it is true. It should use `slotFrame`.
4. A division by the machine's own rate can meet rate 0 through rounding (halted and locked): only the fuzz found ours. Run `controls_fuzz --unit --kinds <key>` with several FUZZ_SEEDs.

## Tests (their owners')
5. `test_hollow_factory_client.py` imports poses.js but not poses_all.js: a live kind's pose reads "not in HOLD_KINDS". With `await import(JS + '/hollow/poses_all.js')` after line 182 the carousel's line went away (tried in a scratch copy).
6. `test_hollow_controls_fuzz.py` S4: `economy` has no `_fail`. F-8 needs tk_lab and tk_ward, which `--kinds` leaves out.
7. No real session yet: the runner has no `--world`.

## Economy
8. Nothing consumes the study `reflex` yet (the bell teaches it).
