1. cantor.py NOTE_KEYS: please add `washed`. Cantor.note drops keys it does not know from the woman's note, so a note taken while she
   stands aside loses `washed` until the lane's next turn (work writes it again): no wrong exit, at worst a beat later.
2. tests/test_hollow_chores.py, "the hub's fallback (no row ...)": assumes no kind has service rows; red for the first that has.
3. Expectations of "no kind live": test_hollow_minds2.py ("no factory kind is live yet"), test_hollow_factory_client.py N-5b (n == 40; now 44,
   moved [], errors []) and "every holding kind's pose is in HOLD_KINDS and is the server's hold.k" (names lavage; the same name on both sides).
4. tests/test_hollow_controls_fuzz.py S4: see the report's line for what is still red; with --kinds lavage its twin world holds no lavage.
5. panel_math._l_lavage: load 0.60 at the hive's ordinary pace, so an ordinary slow walk reads HEAVY and BAD in the slot map.
   Proposed: a factor of about 0.3 on the pace term.
6. The `miasma` a dirty deck should raise has no target in the code, and no rule but intake sends anyone back to the Lavage when her
   hygiene falls under 0.35 (economy allocation). The page promises neither now.
7. tests/test_hollow_shaders.py, "every kind covers pixels near": it stands every kind 4 m from the next with an empty tile. The lane is
   18 m long, so its ribs stand in front of drover, consoler and lexicon. Fix: hide the other groups while one is measured, or space them.
8. tools/dump_kindspec.py dumps the rows without importing the device modules, so the verbs compiled from a kind's Controls are missing:
   the registry suite is red for any live kind with a Controls table.
9. A `looks` default of another hue than the hive's (lk_hue in Controls) recolours a fresh machine at the first slider: other kinds that
   give one have the fault this one had (LESSON 69).
10. A vented floor runs, but the settle books no torque for it: the effect `stop` marks the machine stopped (economy).

State on factory-next 3076f61c: 2, 3, 7 and 8 no longer show. 1, 5 and 6 stand. 4: the fuzz's twin world still offers the lavage (and carousel) no verbs.
11. tools/hollow_devices_gallery.mjs line 248: `const H = 128`. The world is 192 high since 51769db0 (web/js/shapes.js WORLD_H), devices.js reads
    that, so the gallery finds no device: an EMPTY stage for every kind, and rc 0. Fix: 192 (or import WORLD_H), and fail when a picture has no device.
12. runs/devkit/demo/client (check.mjs line 28) and demo/look (_device.mjs line 23): the same 128. run.py `start` copies only js/ and js/hollow, and
    look/_mods.py only those two: web/js/kit, weapons and android are needed now. Working copies: out/d3-lavage/client, out/d3-lavage/rep2/look.
13. Red on factory-next itself: test_hollow_chores.py 2 (ganglion `_` tend 1.622; Hush Cradle skirt), test_hollow_people.py 40 (crowd agreement),
    test_hollow_cantor2.py 1 (F2: ganglion, murmur, yoke).
