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

- **For everyone** (WP-21's suite; found by thorn, red or green by chance for any kind whose release has a timed step): `tests/test_hollow_controls_fuzz.py` `Walker.advance` moves
  `tick_n` by an even number (2.0 s = 40 ticks) while `Devices.update_held` works on every other tick by `hash(n.id) & 1`: with an odd hash (Python's hash seed is random per run)
  the woman in the world never ticks at all, and I-PREFIX says "out after 1 of its steps ... no worse ([])". Reproduction: `PYTHONHASHSEED=0..3 python3 -B tests/test_hollow_controls_fuzz.py --kinds thorn`.
  Fix: in `Walker.__init__`/`advance` set `w.ahold_rt["par"] = H.s.tick_n & 1`, or add 1 to `tick_n` and call `update_held` twice.

- `tests/test_hollow_kind.py` `u5` (wp31r): "it makes <res>" asks every stock in `makes` for a whole unit within 48 game hours of a new, undosed woman. A row that says 0.0 (by the event: U-E
  treats it so, `records_made` skips it) can need longer: the Thorn's first press is due five days after the first dose, so `FAIL U5 it makes serum: 0.000 in 48 game hours` is red by design.
  Reproduction: `test_hollow_kind.py --kind thorn --only U5`. Proposed fix: skip where `makes[res] == 0.0`, or call `REACH["makes:<res>"]` first. The Thorn's own check `_press` counts the serum
  from the press to the rack (3 x titre doses, within 2 %).
