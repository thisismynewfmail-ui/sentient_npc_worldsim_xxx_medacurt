# Doc delta of WP-D4.1 `orrery`
docs/hollow.md: in the list of device kinds, the Haem Orrery is live (block 497, deck 2, the Sanguine Hall, one place): see docs/hollow-kinds/orrery.md.

Against the plan's text:
- `tilt` is the couch's lean (1.0 while drawing, 0.4 while the bowl runs home, 0 empty); `fl` counts whole flasks on the rack, 0 to 3.
- Two verbs beyond CONTROLS 4.2.1: `warm` (care) and `unseat` (sabotage, behind the petals' order lock: it spoils the rack).
- The exit for blood loss is 0.14, not the stop's own 0.12, so the machine stops itself first (F-3).
- The rack is the kind's own tray: haem is a vein fluid and `logistics.put` never fills a tray with it. The first three units stand there, the rest goes by vein.
- A flask is taken off the rack by the kind itself, because `economy.LOOT` takes haem from the bank (needs.md).
