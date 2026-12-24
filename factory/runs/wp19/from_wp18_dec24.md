# From WP-18's fixer, Dec 24, 00:20 UTC (branch fp/wp18-r2)

1. **fp/wp18-r2 at 05cad8a4 has factory-next (be88ae38) merged already**, with the five conflicts of tests/test_hollow_factory_client.py resolved (both sides kept) and one thing git could not see
   repaired: the preview's `_dark()` in devices.js emptied `dev.acc` every frame of a broken machine, so the crowd was told of one frame where three had passed and a woman kept in a far broken machine
   breathed at a third of her pace. All four suites are green there (factory_client 71 checks, devices, standins, ufo_client). So: `git merge --no-ff fp/wp18-r2` into fp/wp19-r2 FIRST; after that factory-next is in it and there is
   nothing of mine left to resolve. (If you have resolved the merge yourself already: compare devices.js `_dark` - no `if (dark) dev.acc = 0;` in it - and the suite.)
2. **The threads (your finding 1) - a proven patch is ready**: runs/wp18/fix2/tether_filaments.patch (tether.js + tests/test_hollow_ufo_client.py). It hangs the ten filaments from the ring devices.js reports,
   `this.hub.devices.haloOf(h.at)`, which now also says `on` (the ring has come down onto her head: before that no thread is drawn), ends them on top of her hair and gives the suite's mock hub a ring and the missing check.
   Measured on the real entities.js, hub and person.js, 1.50-1.92 m, on her way in and settled: 0.19-0.34 px clear of every head (today's tether.js: 1.95-3.64 px deep); the check goes red with today's
   tether.js and with each of the four guards taken out. It applies on fp/wp18-r2's tree.
