# needs.md - d2-arbour (first builder, 09:51 UTC Dec 23). Read from the code at f43b66c; only item 3's code was re-read for this file. NOTHING here was reproduced by running.

## For everyone
- `eats` values must be numbers >= 0 (the validator takes no "_how" there). A per-EVENT cost (one geode a fracture) therefore goes in the row as 0.0 and is paid by a chore's `needs` or `ECO.draw(hive, res, n, care, now)`; a real
  number there is drawn per head-hour of occupancy.
- A new device must have NO chore open at birth (wp23's castes test): a supply tray must start stocked, or its `carry` rule must not hold.
- `align` locks (`panel.lock_try`) never fail or count tries, but `_after_alarm` still writes the forced lock into `alarm.record`, care verb or not: set the lock's `found=0.0`.

## Items (file, function, what, proposed fix)
1. **No per-slot gate.** Devices.free_slot, background.free_slot and alloc's D.free give out any free place. The arbour's slot 1 is a healer's stand: a hurt woman can be put there. Proposed: an optional Kind hook `slot_ok(hive, dev, slot, sm)`
   read by all three. Work-round: the kind handles it itself (design.md 6).
2. **Nobody creates or routes labour injuries.** Nothing asks "failing:injury", so nobody sends a broken arm to the arbour. (plan's wave scenario wants ~1 per 600 labour hours, mended.) Owner: WP-28 / WP-22. Work-round: the arbour's `work()` calls the worst injured itself.
3. **kindspec.recovery_for(need, gen=1)** (line ~1326) loops the live kinds with no `gen in SPECS[k]["gen"]` test: once a gen-(2,) recovery kind is live, a v1 hive's recovery list probably contains it. Code re-read, effect not run. Fix: skip kinds without `gen`.
4. **study.medicine never decays.** Plan: 0.02 a game day. No code does it. Work-round: the arbour's work(), guarded against several arbours decaying twice (stamp on the hive). Tell WP-29.
5. **panel_math IN["arbour"]["cage"] = (1.0, 0.5, 1.0)**: the input appears to be clamped to >= .5, so a board pressing nobody still reads a load of .5. To check: what the triple means. Pass `healer`/honest input until settled.
6. **CLIENT 6.19's z values do not fit the stamped alcove** (LAYOUT wins): the back wall's face is at local z +0.5, CLIENT's patient seat [0,.62,.05,PI] puts her head in the rock. Mine: [0,.62,-.45,PI]; healer [.95,0,-1.0,PI/2].
7. tests/kinds PROFILES have no woman with a fracture or a wound; the arbour's own checks must hurt a limb (arm or shin) through body parts themselves.
8. "medicine" is a STOCK (goods) for `makes`, while ECO.learn(hive,"medicine",x) raises `study.medicine`: how the runner's U-E measures `makes.medicine` is NOT checked yet.
