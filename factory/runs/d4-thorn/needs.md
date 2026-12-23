# needs.md d4-thorn

## For everyone
- `st["clue"]` belongs to the panel engine once a kind has a Lock: `panel.ensure_clues` writes `{lock id: pattern}` there. A kind's `paint()` that writes its own number into `st.clue` kills the clue the player reads.
- A release `Seq` whose steps are only offered on SOME visits (a press line, a mask that is sometimes on) turns `I-PREFIX` red: every step must be offered within 40 clock s of a rested woman sitting down.
- `devices.hold_marks(hard=False)` at a release puts a temperature ABOVE the one before it back, never one below: `give_back` may cool her.

## tests/test_hollow_captive_mind.py `scen()` (owner: the captive-mind suite; shared)
- Reproduction: `python3 -B tests/test_hollow_captive_mind.py --no-world` with thorn live: `every device kind's every mode is reached (['thorn.fever'])`. The scene never ticks the device, so nobody in it ever has a fever.
- Fix: in `scen()`, beside the `dizzy/faint/cold` branch: `elif mode == "fever": b.temp = 38.5`.

## tests/test_hollow_controls_fuzz.py (shared; red for every kind, `--kinds frame` too, on f43b66c)
- S4 `sec_care`: `ECO._fail(...)` does not exist in economy.py any more (AttributeError). F-8: with `--kinds <key>` the two stand-in dials it looks for (`tk_lab`, `tk_ward`) are not in the run.

## tests/test_hollow_minds2.py M4 asserts that no factory kind is live: any live kind turns it red.
