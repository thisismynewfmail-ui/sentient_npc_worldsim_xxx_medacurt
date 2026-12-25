# d2-palate: what other packages need to change (state of Dec 24, factory-next 3076f61c)

1. **tools/hollow_devices_gallery.mjs:248** `const H = 128`: the world is 192 high, so the gallery draws NO device of any kind (palate and
   yoke: "drawn 0.00 %"). Fix: 192 (or WORLD_H). It also draws person.js's old body: add `await import('/js/folk/index.js')` before
   devices.js (hollow_people_gallery.mjs:287 has it). Proven in a private copy with both lines: all gates pass.
2. **web/js/hollow/standins.js standinB()**: the crowd's figure has the old proportions, live people the new ones (folk/measure.js: arms about a
   quarter shorter, other shoulders). test_hollow_people "the crowd's figure within 2 cm of the live woman" fails for every kind (0.13-0.37 m).
3. **Every kind whose hands hold something**: a reach solved with person.js's constants misses on the new body (`B.grip` is set there: shoulder
   y chestH - 1.62, x (chestW + armW)/2 - 0.05, grip lowerArm - B.grip). lexicon's own check fails so (110 mm); chores.js may too.
4. **sentient/hollow/hive2/deck3.py gut()**: the landing's rail (HOLLOW_BARS) stands inside the gut (the coordinator's look, point 2). Fix: the bars
   behind each fold, two high and five wide, become `hollow_socket` parts of the device. runs/d2-palate/rail_deck3.patch has the lines; it
   was made on the older file and no longer applies as it is. NOT done: not my file.
5. Suites red on this tree, not palate's: test_hollow_chores (ganglion's tend row 1.62 m; the Hush Cradle's skirts), test_hollow_cantor2 F2 (its
   answer kinds: ganglion, murmur, yoke), test_hollow_people (2 above; drover, lexicon, inmost, murmur, ganglion: fit).
6. devices.py TILE_V2 (still off): `g.ax` is the gut's centre, the model stands at its anchor: leave `ax` out for `palate` before it turns on
   (tests/kinds/palate.py fails then, on purpose).
7. alloc.wants: a kind is wanted for its first product; the Palate makes gel without a taster, so women are seated for gel they do not add.
8. Nothing reads yet that home gel hushes the women fed with it, or that gel_q lowers refused meals. A wrong lock answer has no noise hook.
