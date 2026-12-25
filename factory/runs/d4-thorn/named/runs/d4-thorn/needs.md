# NEWEST (Dec 24-25, repair on factory-next 3076f61c). All shared, none edited here; the older entries below are settled where the suites are green now
1. **tools/hollow_devices_gallery.mjs draws no machine at all, of any kind**: line 248 `const H = 128`, devices.js counts with 192 now. Its rc is still 0 ("gates failed" is only printed). Fix: `const H = 192`. The same stale 128 in
   runs/devkit/demo/look/_device.mjs and runs/devkit/demo/client/check.mjs; look/_mods.py and client/run.py must copy ALL folders of web/js (kit, folk, fauna, ...). Patched copies: /tmp/claude-0/s/520430061618/scratchpad/d4-thorn-private/lookf, client, mt/tools.
2. **Galleries and handbook checks still draw the OLD people**: the game makes them by `web/js/folk/index.js` (HumanModel.Person). Add `await import('/js/folk/index.js')` after person.js in the gallery (and in _device.mjs). THE NEW FIGURE IS
   ANOTHER BODY: arms 37 cm shoulder to grip (were 48), legs longer, trunk slimmer. EVERY kind that solves a hand, a foot or a back must be looked at again (Lexicon's own check is red for it). Measure with `model._boxes()`.
3. **tests/test_hollow_people.py**: "the crowd's figure within 2 cm of the live woman" is red for every kind on plain factory-next: standins.js still has person.js's proportions. Owner: whoever keeps standins.js.
4. test_hollow_chores.py (ganglion's tend row, the Hush Cradle's skirt) and test_hollow_cantor2.py F2 (ganglion, murmur, yoke): red on plain factory-next too.
5. For every kind file: a module-level `{ r: 0.5 }` handed to `_spanK` is boxed at each write in the new client (shared hidden shape with another `{ r }`): give it a first key of its own.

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

- (Settled: the runner's U5 on makes by the event; green since fp/wp31r 9c9975f.)

## For everyone, on factory-next edca05be (added by d4-thorn; the items below this section are older: the fever scene, F-8, the runner's U5 are repaired there)
- **Registry, red once a live row has mind events (seen with the Thorn; by the code any such row does it); the Cantor suite's "purity" check too**: `sentient/hollow/kindspec.py` imports `EMOTIONS` from `..life.mind` when it checks a live row's events (20e7e083); the suite says "kindspec in a clean interpreter
  loads nothing of the game but its rows (extra: sentient.core, sentient.life...)". Seen with the Thorn live. Not seen on factory-next without a live factory kind. Fix: let the suite allow life.mind, or read the names without importing them.
- **The lock's key in the browser stays live when the lock's state is "none"**: `web/js/hollow/widgets.js`, the lock widget ("Try the rings"). `panel.lock_state` says `st: "none"` with a `why` while the lock verb's own `when` refuses,
  and the browser still sends the act. Reproduction: `test_hollow_panel_kind.py --kind thorn` -> "every control pressed ... ('glyph', None, 'not offered')". Any device lock that is a later step of a sequence. Cause: line 1806 `['shut', 'open', 'out'].includes(v.st) ? v.st : 'shut'` turns "none" into "shut". Fix: let "none" through (the key is then disabled by line 1815) and show `why`.
- **`tests/test_hollow_panel_kind.py` cannot reach a verb that needs a state**: `drive()` acts every release step at once, so the woman is out about 70 clock s after she sat; "never offered" follows for `gall` (a fever over 37.2),
  `skip` (its own `warm=60` lies past the prick at 45 s), `vials` (a vial in the rack), `flood` (a press). `test_hollow_kind.py` U6 acts all four through `REACH["verb:..."]`. Fix: use the same REACH.
