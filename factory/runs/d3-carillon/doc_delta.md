# d3-carillon: what the shared documents should say

* No `st` key added, renamed or dropped: `wedge`, `muf`, `scr`, `call`, `clue`. `clue` holds the panel engine's `{lock id: pattern}` and is written from `work`, before any panel is opened.
* CLIENT 6.5: the ring is an oval, 1.64 x 1.25 m, not a circle of 1.7 m (the galleries' rails stand at 2 m and 1.5 m). Tubes are 1.35 to 3.9 m long. A stroke every 0.45 s (fx.js), not 0.6 s. The hammer is a pointed bone crescent.
  Near 13,956 triangles, 9 draws (10 with muffles, whose instances come on top of the 14,000); far 2,892, 4 draws.
* CONTROLS 4.1.5: "In hearing" is on the `hive` tab; there is no `hearing` tab. The cosmetic `peal` sets only the ring-on of the tubes until fx.js reads it.
* INTEGRATION: an order's `call` is a hall's name, `med.calls` is keyed by pattern; `dev_carillon.pattern_of(hive, order)` translates.
* The row names the framework's verbs too (`ov_open`, `ov_push`, `retune`, `rekey`), as the registry's dump requires.
* No `pose_carillon.js`: a fixture has no pose module, and the stub generator writes none.
