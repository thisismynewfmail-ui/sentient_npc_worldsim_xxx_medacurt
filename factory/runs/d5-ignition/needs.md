# WP-D5.5 ignition: what other packages' files need (as of factory-next edca05be)

## For everyone
- Do not name a module constant `S` in a kind: `build()` has `const S = D.S`, `S[0]` is then undefined without an error, parts stand at NaN and are not drawn, and the sheet still "passes". Look at every moving part and light from its own side.
- `biomech.ribbonStrips.set` and `pulseStep` box numbers every frame (8 KB a frame here): write ribbons and phases in your own arrays. A number worked out in the call `chain.set(...)` boxes too, but only while the chain moves: take it from a plain Array made once.
- Read the tile's `st` once per tile into your own numbers. A long `frame()` that reads `dev.st` is slow again after each new tile.
- Two eased numbers that multiply (an instance's colour and the material's `uI`) break the light rule together though each keeps it.

## Requests
1. **The launch and the black start do not ask the spire.** `sentient/hollow/cantor.py` `_launch_plan`; `sentient/hollow/economy.py` `black_start`. Read in the code: charge is drawn with no test for 90 s or a heart over 130. The gallery holds only its bolt back, so a ship can be gone before the bolt is seen. Fix: ask each running gallery an optional `may_arc(H, hive, dev, now)` first; if no, try the next beat.
2. **U-E expects the bare row number.** `tests/test_hollow_kind.py`: 0.4559 for 0.5, -8.8 %, because the design's factors (0.6 + 0.4 calm, 1 - 0.5 unrest) are at work. `REACH["woman"]` with no fear does not help: the unrest share stays (-5.4 %) and U-W and G4 turn red. Fix: compare with row rate x the kind's `eco_units`. This is the one red of this kind's runner.
3. **`kindspec` loads the mind.** `sentient/hollow/kindspec.py` l.958 imports `life.mind` for any live row whose events carry feelings, so "a clean interpreter loads nothing of the game" is red in `test_hollow_registry.py` and `test_hollow_cantor2.py` once such a kind is live (green on factory-next). Fix: a copy of the names beside MIND_SIGNS, held equal by the registry suite, as that comment already says of the others.
4. **`economy._fail` is missing.** `tests/test_hollow_controls_fuzz.py` S4: red on factory-next too.
5. **"each refusal is counted"** (`tests/test_hollow_safety.py`): `devices.REFUSED` holds 567 entries when it is asked, its limit is 500, so the dynamo's words go under "...". Measured. Green on factory-next, red with one live kind more. Fix: empty REFUSED before that check. Its three other reds are factory-next's.
6. **The looms' bound hangs on the seed.** `tests/test_hollow_ground.py`, "somebody at the looms" wants 15 of 37 looks in a medium archive hive: seed 3 gives 16 on factory-next, 12 here. Over seeds 3 to 10: factory-next misses it in 5 of 8 (mean 13.6), this branch in 6 of 8 (mean 12.6).
7. **"Not shed within 6 gh of a planned launch"** (economy_minds): `economy.eff_shed` has only the doctrine's step.
8. **The gallery tool** (`tools/hollow_devices_gallery.mjs`): no `g` on its tiles, so the outer plan is only seen through a patched copy, and no cell for off, slack belt or strike; the review also says "no hold-to-confirm verb", though the chains are held 1.0 s.

Solved upstream since the first list, and used here: service points per layout, one effect for several rings, N-5b, the live-kind pin, the mode `fear`, U5.

**NEW, Dec 23 12:03 UTC, binding: read the last part of `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-ignition/from_coordinator.md`** (merge factory-next ecde7dd before the last gate; blocks under the models are no longer drawn).
