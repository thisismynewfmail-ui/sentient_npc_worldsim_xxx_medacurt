# WP-D1.5 `galley`: builder's report

Built in its seven files, live, merged with factory-next edca05be (per-kind runner: fp/wp31r 7adb5dd through b7de72e5). owncheck: CLEAN (7 files).

## Suites (final tree, exported; through hrun; logs in logs/)
| suite | result |
|---|---|
| test_hollow_kind --kind galley | PASS. Skipped by the runner itself: G4 (hollow.takeable is not there yet), U-C's unseen hand (chores.py is not there yet), U-E's crowns |
| lines, words, devices, captive_mind --no-world, shaders --kinds, factory_client --kind, people --kind, chores, standins, holds, minds2 | PASS |
| check_mind.py --kind galley | 0 failures |
| test_hollow_panel --kind galley | 1 RED (new check in factory-next since 4d83f02a): held tab 0.36 ms on a quiet run (0.52 loaded) against 0.3; 1.42 before I rewrote `vals`. About 0.22 is the panel's own (needs 1) |
| test_hollow_registry | 2 RED: v1 equality of the crowned gate; the import of life.mind (needs 2, 3). The bare base passes: both appear because a factory kind is live |
| test_hollow_controls_fuzz --kind galley | the walks pass; 1 RED: S4 `economy._fail` (base too) |
| test_hollow_cantor2 --kind galley (timed) | 4 RED: purity (needs 3); three timings, 3.6 / 3.3 ms against 3.0 (the base: 6.3 / 5.8 in the same hour) |
| test_hollow_safety | 5 RED: three on the base; "nothing undeclared reaches it" (opening the panel writes st.clue) and the refusals' count only with the Galley live (needs 4) |
| test_hive_gen2 | 1 RED: `build_hive2` too slow (5 plans; the bare base 3 plans) |
| test_hollow_economy | 1 RED: its own run time, 3.62 s against 3; the bare base passes, close to the limit |
| test_hollow_panel_client | PASS |

## Real session
The runner has no `--world` yet. A scratch script on fp/wp30's tree (the v2 beat), seed 4242: three hives grew a Galley each on block 509, women were seated and rowed (24 strokes a minute); by the real player's
panel `crack`, then `openv`: sap 0.734 -> 0.20 and held there, the true rumour `door` born, no error, everybody alive. **Not working yet, and not in my files:** low sap makes no door slack (needs 0), so the doors cannot be forced. With v1's beat (factory-next as it stands) the sap line does not move: that needs WP-30.

## Numbers
9 draws near (budget 12), 29,764 triangles (30,000), 16,230 static vertices, far 1,317; largest glow step 0.20 (0.25). Spec 15.2 kB (16), held message 1,474 bytes (1,536).

## Base compared
edca05be, bare, in the same hour: registry, economy pass; controls_fuzz, cantor2 (timings), hive_gen2 (time), safety (3) are red.

## Pictures
`F/out/d1-galley/final/` (all sheets, review.md ticked) read in full; in `people/` (shot again on the final tree) the Galley's rows of hollow_holds, the stand-ins and the Wright's chores were read, the other castes' and kinds' sheets were not. Clothed, neutral, nothing sexual, no gore.

## check_fit.py (out/d1-galley/check_fit_slot0.txt, slot5)
Soles on the plate at 1.50, 1.67 and 1.92 m. Still named by the tool: hands round the oar (a box hand closes on a bar, 14 cm by its measure), up to 6 cm of forearm against the loom's butt for the broadest woman, 5.7 cm of
a foot on its plate at 1.92 m, and a long skirt's cloth through the bench (person.js drapes without knowing seats).

## Deviations
- Seats as the hall builds them (x +-2, facing the drum), not CLIENT's +-1.3; oar swing +-0.185 rad (what arms reach), not 0.55; crank wheel at the stern, geared by rack and rod; crown leads to the spine overhead.
- Budget 12 / 4 / 30,000 (the class's), not the plan row's 9 / 4 / 20,000.
- "Load on her" weighs the stroke by what she has left: 0.5 fresh, 1.0 at her shift's end; raw stroke x rate read "critical" from the first minute.
- Looks: "Breath of the hull" instead of "wet" (gloss is fixed in the materials).
- An idle or eased oar gives a little strength back (to 0.40). The slot map shows strain, pull and strength; the crown's grip is in her own section.
- The coupling is worked at a lever by the hall's stand; the design's valve chore does not exist (nobody would reach it from there).
- The crown's burn is the event `white` (`pulse` acts by itself in captive_mind).
