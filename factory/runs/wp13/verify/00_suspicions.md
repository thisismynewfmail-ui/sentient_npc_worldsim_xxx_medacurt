# WP-13 + WP-20 verifier: what would be wrong if the builder cut a corner (written before running anything)

WP-13
1. from_spec copies only some attributes, or copies values that differ from the old class values (R-2 must be exact;
   my own dump at 76526d4 vs HEAD).  `recovery` now a dict/None: any `== True` / `is True` reader breaks.
2. held_flags: the old faint rule named pose "beam" (no KindSpec row?) - a kind without a row now shows "unconscious".
3. Cantor rng draw order: staff_v1's loom roll must short-circuit as v1 (`doctrine == labor or rng < 0.25`), the berth's
   0.15 roll drawn only when reached and only once (two berth exit rules would draw twice).
4. exit_of memory: "read" from the index OR the live record; berth's draw default ("frame",) vs ("berth",) elsewhere.
5. gallery _rested: strict inequalities (plasma < 0.2, strain < 0.3, hoarse < 0.5, bone > 0.8); junk/None handling.
6. _order crowned set: CROWNED + kinds_with_hook("serve") must be exactly (loom, dynamo, vine).
7. RECOVERY order/type; v2 hives' recovery_for(vital, 2) dropping kinds (berth without air) - by design (F-3)?
8. test_hollow_registry R-11 "frozen v1 code" really frozen (copied from 76526d4, not from HEAD); mutations real.

WP-20
9. lk/g never reach a browser (TILE_V2 False) - acceptance "published as lk" only on state(); chunk.py unowned.
10. looks cleared on EVERY path that empties a slot (devices.py and other modules writing dev["occ"]); state() publishes
    lk[i] without checking occ[i] -> a stale look = a ghost stand-in in an empty place.
11. g.sc equals body_at minus the anchor within 1 mm at all 4 rotations; point() transform of wheel/peal correct only if
    to_world is affine for floats.
12. temp_band: every v1 row (35.9, 37.7) -> no v1 change; a band outside [30, 41] falls back silently.
13. pw = economy.power_at: v1 unchanged; v2 hive without eco -> exception path.
14. Devices.at: hpart via world.get_tile - does World have get_tile(x, y, z)? Junk cells.
15. session_end: only in-world first touch; never 0; out-of-world holds never get end_t; the test's claim.
16. Private-key migration: migrate_record / set_private called anywhere in production?  published() drops keys the v1
    browser reads?  stepped() wired or dead code?
17. hold.k per slot: pose_of; arbour/healer via a synthetic kind in the test.
18. save_v1 fixture really made at 2ace123 (no "gen", v1 hive, held women, "scar"); ages adults; nothing sexual; loads on
    the current factory tip too; test checks real effects (scar faded: snapshot mark absent, not just a field).
19. hooks.py cage_blame: v1 exactly 60 (HIVE_R 44 + 16 with no "r"); v2 its r + 16.
20. Mutations claimed (5/5, 11/11) - rerun them.
