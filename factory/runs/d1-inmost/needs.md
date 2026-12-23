# Needs of WP-D1.1 `inmost` (after repair 3, factory-next ecde7dd3)

Reds that remain, none in my files:
1. DECISION AND PATCH: tests/test_hollow_kind.py U-E expects a flat 0.125 lumen a game hour; the design says 0.125 x flow (integration.md inmost row, economy_minds.md 213 and 857), and flow is about 0.8 for the runner's woman. The code follows the design, so U-E is red (-21 %). Fix: runner_rate.patch beside this file (`git apply`): works() counts what came over the share the kind's file says is due (RATE = {"lumen": ...}, already in tests/kinds/inmost.py). Tested in a scratch copy: inmost 0 failed, frame and loom unchanged, and a wrong rate is still caught (+12.6 % for the earlier 0.8 knee). If you prefer a flat 0.125 instead, amend the design rows.
2. (done in factory-next ecde7dd3: the feelings are plain data in kindspec.)
3. test_hollow_controls_fuzz S4 calls `ECO._fail`, which economy.py does not have: the same red on factory-next. With runs/d1-inmost/verify/fuzz_shim.py standing in for it, S4 passes for inmost.
4. On factory-next itself: test_hollow_words is red on 'intimate' / 'buttocks' in devices.py:153 and kindspec.py:87, 88, 812 (allow those lines in the suite); test_hollow_chores is red in about 1 run of 15 (maw collect, 0.051 m against 0.05).

Things to know:
- test_hollow_castes2 is only on fp/wp23: run in a scratch merge of my branch with it, no FAIL for inmost (seeds 1 and 77).
- tools/hollow_devices_gallery.mjs passes no `g.ax`, so the Heart's anchor cube, console and Wright stand at the hub in it. Passing KIND.demo.g would show them in place.
- The tile carries no opening radius (g.R). The stays and vessels are set for both widths: in a small hive every point of their roots is under a solid cell, in a medium one the axis of each is, and part of the flare overhangs the edge.
- economy.settle's flow and temper do not know her fear, rest and hold: dev_inmost writes the lines after each settle.
- `line temper` is read by nothing in alien_mind yet (WP-23).
- review.md's boxes (out/d1-inmost/repair2/std): an earlier scripted tick was refused; every box is answered in words there. An independent reader should tick them.
- For everyone: `dev.kv` in a client kind is '<kind>:<variant>', not '<variant>'. My froth at the console was silently never drawn because of it.
