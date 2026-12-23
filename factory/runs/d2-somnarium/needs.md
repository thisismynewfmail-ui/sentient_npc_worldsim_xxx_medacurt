# needs.md: d2-somnarium

## For everyone
1. **A kind with several places must set `KIND.origin`** to the centroid of its server body frames: `Devices.geometry` sends that centroid as `g.ax`, and without `origin` the browser draws the model metres off in a real hive. The galleries and devkit run.py do not show it (their tiles carry no `g`); only test_hollow_factory_client.py (N-5b) does. It is judged only once the row is live.
2. Rates that only mend belong in `recovery.rates`, not as `med.<field>.in` (U2 measures `in` on a rested woman, who has nothing to mend).
3. test_hollow_captive_mind.py calls `captive_mind.tick` without the kind's own `tick` and has no `H.devices.get`: a mode that depends on your device's record must be readable from `feel` without it.

## Faults in shared code (none edited)
- **kindspec.py `recovery_for(need, gen)`** ignores the row's `gen`: the first live gen-2 recovery kind enters the v1 orders (`mend_kinds(1)`, `staff_sources(1)`, `_stock`, `first_station`, `fallback_for`). Reproduce: `KS.recovery_for(None, 1)` on this branch gives ('somnarium', 'cradle', 'berth'). Proposed: skip a kind when `gen not in SPECS[k]["gen"]`, as `machines()` does. Turns 6 lines of test_hollow_registry.py red.
- **kindspec.py `recovery_for(None, 2)`** (a failing woman whose vital is not known) puts the Somnarium, prio 1, before the cradle, though a bed treats strain and energy alone. With a known vital it is right ('blood' gives cradle, berth). Proposed: for need None, order by how many needs a kind treats.
- **test_hollow_registry.py, test_hollow_minds2.py, test_hollow_factory_client.py** count the live kinds as they were (14 live; "no factory kind is live yet"; N-5b `n == 40`). They go red with the first live factory kind.
- **test_hollow_factory_client.py line 182** imports poses.js only, so any registered pose reads as missing from HOLD_KINDS. Importing poses_all.js first cures it (tried in a scratch copy: only `arbour` stayed). `arbour` is red on factory-next itself.
- **test_hollow_people.py --no-browser** on factory-next 4bf2378: its scratch copy leaves out the pose_*.js files poses_all.js imports (ERR_MODULE_NOT_FOUND pose_carousel.js).
- **test_hollow_controls_fuzz.py S4** on factory-next 4bf2378: AttributeError, `economy` has no `_fail`.
- **fp/wp31r tests/test_hollow_kind.py U4** does not see the framework's own `phrase` word, which comes from `ah["phrase_ev"]` and not from a kind's tick: a `phrase` row in `mind.events` reads "never reached anyone". It does arrive: this kind's own check proves it.
- **hollow_devices_gallery.mjs --help** renders for real (no help flag).
