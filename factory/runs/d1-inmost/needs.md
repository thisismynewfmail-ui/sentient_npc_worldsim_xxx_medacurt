# Needs of WP-D1.1 `inmost`

Reds that remain, none of them in my files:
1. tests/test_hollow_minds2.py: "no factory kind is live yet" pins that no kind is live. Fix: filter KS.live_kinds() to the test's own.
2. tests/test_hollow_factory_client.py: `PO.HOLD_KINDS` is read from poses.js alone, so a registered pose is unknown. Fix: import ./hollow/poses_all.js (or ask poseNames). "N-5b" pins 40 cases; the case list takes every live kind (44 with the Heart). Fix: count from the table, or only v1 kinds.
3. (Solved on factory-next d6a9bea: the people suite follows bare imports; green here after the merge.)
4. tests/test_hollow_controls_fuzz.py S4 calls `ECO._fail`, which economy.py does not have.
5. Runner (fp/wp31r): SpyMind notes only words in evs, so `phrase` (ahold.phrase_ev, read inside captive_mind.tick) is never counted. Fix: note `ah["phrase_ev"]` / `["tap_ev"]` in SpyMind.tick. With it U4 passes; my own check proves she hears and answers.
6. Runner U-E: `FIT` does not pin fear, and lumen is 0.125 x flow (ECONOMY's row), so a woman with fear 0.3 gives 0.100. Fix: treat goods scaled by an OWN_FORMULA line like the line, or pin fear 0. My own check holds the made cells to 0.125 x flow x rate.
7. tests/test_hollow_logistics, _framework2, _growth, _background, _plan_msg fail alike on factory-next 4bf2378 (compared line by line).

Things to know:
- economy.settle's flow and temper ignore her fear, rest and hold: dev_inmost writes the lines after each settle. A settle that asked the kind would be cleaner.
- `line temper` is read by nothing in alien_mind yet (WP-23): slower or quicker units are shown on the panel, not yet acted out.
- tools/hollow_devices_gallery.mjs places no `g.ax`: the Heart is drawn at the anchor and its console is left out. The tile's `g` from KIND.demo would show it.
- The anchor's block is a plain cube: its texture is WP-31's; the wheel, horns and branch sit on it.
- fp/wp28 points at an unrelated commit (3fcfc27): not merged, so the floor suite did not run.
