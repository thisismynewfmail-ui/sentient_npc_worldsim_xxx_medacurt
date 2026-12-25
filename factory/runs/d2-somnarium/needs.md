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

## Repair after the verdicts (2026-12-23)
- **`held_h` in the Cantor's snapshot counts from her capture (`taken["t"]`)**, not from this bed: measured 24.0 against 0.22 h in bed. An exit rule cannot say "after a night here". Proposed: a DSL path `since_h` (hours in this place). Until then the kind's Keeper does it (`proc.due`, `lead_off`).
- **alloc.rosters decides at the bell** while those called up may still be walking: their bed counts as taken until they arrive. In a visible hive (probe with fp/kits, 33 call-ups) nobody was left without a bed; out of the world a walk takes 155-196 clock s, called women land 100-130 s after the bell. Proposed: rosters() counts a slot whose occupant has a pending move out as free.
- **A failing woman in recovery** holds her bed over the shift change if no holding place is free (all berths full: probe p_kept, up to 60 h). She is called again each time a place frees.
- **recovery_for(None, gen)** as above: still open.
- **`mind.memories` has no public way to forget one**: this kind drops its own dream memories through `mind.mem._unindex`. Proposed: `mind.forget(m)`.
- **test_hollow_castes2.py** opens the `wake` chore by writing `due` itself: a kind with a bit mask there must accept any positive number (it does).
- **hollow_devices_gallery.mjs, the hue gate** averages every pixel the machine adds, its lit surfaces in the hive's green included: no machine with large surfaces and a blue light can pass (measured 169, `palette` 217; every light of this kind is the palette's). Proposed: measure the pixels of `glow`, `filament`, `fluid` alone.
- **devkit demo/client/check.mjs, "switched off"** lists `dv.uGlowI`, which devices.js drives (0.4 x glowK) and a kind may only read: one false line for every kind.
- **devkit demo/look/check_fit.py** for a lying woman: its room ends 1.05 m from her hips (`lying` is never set, tall heads are not looked at), all heights lie at the 1.67 m seat, and its soles line and the back of a skirt on a bed can never pass. My copy: out/d2-somnarium/fit (lying on, her hips by height as `body_at` has them).
- **kindspec.py `_event`** imports `..life.mind` when a live row has `mind.events`: 'loads nothing of the game but its rows' goes red in test_hollow_registry.py and test_hollow_cantor2.py. Proposed: the emotion names as plain data in kindspec, compared with EMOTIONS by a test.
- **test_hollow_registry.py, dump_kindspec.py JSON == dump()** is red with this row live: panel.py line 1267 puts the controls' verbs (dial, override, retune) and the effect `override` into SPECS when the kind's module loads, and the tool reads the rows alone. Proposed: the tool loads the device modules, or the suite takes its dump() from a clean interpreter.
- **A gen-2 hive in a session has no `eco.shift`** on factory-next edca05be: no roster runs, so no shift change can be seen in a real session yet.

## Repair round 2 (2026-12-23)
- **SOLVED upstream (factory-next ecde7dd3, merged)**: `recovery_for` respects `gen`; `kindspec._event` no longer imports life.mind. shared_fix_kindspec.patch is superseded, do not apply it. `dump_kindspec` is solved in this package's own row (dial, override, retune are named there).
- **OPEN: alloc.py, two faults behind "a rested woman in a bed" (finding S3 of the second verdict).**
  1. `_with_rest`: when an exit's own destinations are full it appends the rest kinds, the kind she is leaving included, so a rested woman goes from one Somnarium to another. Proposed: leave that kind out.
  2. `_best_dest`: sends a woman to a recovery kind without asking that kind's own entry rule (the row's `entry`), so an idle, unstrained woman of a berth is given a bed she does not need. Proposed: ask the rule when prio < 3 (failing women, prio 3, are not asked).
  Reproduce on this branch: `bash verify/run_t.sh verify/rv2_t4.py` (idle woman moved Somnarium to Somnarium) and `verify/rv2_t5.py` (entries with strain 0.0). Fix, applies to the branch as merged: `shared_fix_alloc.patch`. Proven in a scratch tree: rv2_t4 moves nobody, rv2_t5 has 0 entries with strain 0 (20 of 49 before), test_hollow_kind --kind somnarium passes, cantor2 shows no failure but the speed lines.
  A third, not in the patch (the verifier's): exits of equal priority are served by name (nid); by how long each has been due would be fair.
  Until then this kind bounds the harm itself: its Keeper leads rested idle women out as soon as a holding place is free (longest idle stay 7.4 h, was 56 to 84 h).
- **docs/hollow.md** is behind the registry (hollow_docs.py --check: kinds, state, chores, 2 lines each): its owner pastes the tool's page after the merge.
- **shared scratchpad**: two builders wrote to the same helper names (ci.sh, mut.sh) in scratchpad/. Mine ran the other's once: `git commit` in fp-d4-thorn with nothing staged, so no commit came of it (reflog checked). Everything of mine is in d2-somnarium-private since.

## Repair round 2, finished (2026-12-24, factory-next 3076f61c)
- **OPEN: alloc.py** as above. shared_fix_alloc.patch is regenerated and applies to this base. Measured on it, stand-in hive, five days: entries with strain 0 were 18 of 50 (Keepers) and 26 of 51 (no Keepers); with the patch 0 of 36 and 0 of 33. rv2_t4 no longer moves a rested woman from one Somnarium to another. The kind's suite passes with the patch.
- **tools/hollow_devices_gallery.mjs line 248: `H = 128`**, the world is 192 high: every kind's pictures are EMPTY (cradle too: built 0). Fix: 192. Proven in a private copy.
- **test_hollow_people.py --no-browser: the crowd agreement is red for every kind** (40 lines; mode `endure`, up to 366 mm). The same 40 on factory-next itself.
- **test_hollow_chores.py**: `ganglion _ tend` does not reach (1.62 m). The same on factory-next.
- A roster's shift change in a running game waits for WP-30 (beat2 not wired: eco.shift is None in a session).
