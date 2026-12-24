# needs.md of WP-D6.2 `mimic` (built on factory-next 4bf2378)

**For everyone:** a mode named `talk` is read by captive_mind as "talking with the player" and re-chosen every tick: use another name (`answer`).
**For everyone:** big `frame()` functions stop inlining glowStep and friends, and every number passed is then boxed (16 bytes each): move a part into its own function, pass its numbers through a record made with double values, write `lerp`/`slerp` out.

1. **Nothing reads `study.mimic`** (read in the code; grep over sentient/ finds only its writers and the allocator's need). Fix: tell x (1 - 0.4 study.mimic) in `hooks.percept` and `hooks.appearance` (WP-30), and suspicion growth
   x (1 - 0.25 study.mimic) in `town_watch._saw_mask`. What does work today: the reel changes the one Mask's `integrity` / `mask_i`, which those readers already use.
2. **Study decay** is in no shared code. dev_mimic._fade does it for mimic (0.05 a day, while nobody sits at a glass). When `kits` lands decay in the settle, remove `_fade`, or it counts twice.
3. **tests/test_hollow_registry.py, WILL_READS**: wants the literal `ah.get("blank"` in the reader's source; `kindspec.will` calls itself the documented reader. Fix: accept `will(ah, "<flag>"` too. (2 red lines while mimic is live)
4. **Tests that pin "no factory kind is live"**: test_hollow_registry.py (live_kinds, flow graph, dump), test_hollow_minds2.py ("no factory kind is live yet"), test_hollow_factory_client.py N-5b (`O["n"] == 40`; with mimic live 44, none moved).
5. **web/js/hollow/poses_all.js** uses `import './pose_x.js'`; test_hollow_people.py's runner resolves only `export {} from './pose_x.js'`: "registry_run.mjs ran in Node" is red on factory-next 4bf2378 itself, green with that form (I ran it so in a private copy).
6. **test_hollow_controls_fuzz.py sec_care** calls `ECO._fail`, which economy.py does not have: S4 dies on factory-next itself.
7. **test_hollow_factory_client.py**: 'arbour: pose arbour,healer' is red on factory-next itself.
8. **The in-world clue of a timing lock**: devices.js gives a kind no server real time, so the drum in the world cannot show the lock's phase; the panel's ring does. Fix: `f.rt` from the snapshot's clock.
9. **The Mask's `seat` candidate** (WP-23) should walk a Mask to `dev["mask_seat"]`. The glass works without it (the reel is wound for the Mask sent to her town, or the worst face); with it `st.mask` is 1 and that Mask gets the reel.

## Dec 24, after merging factory-next 3076f61c
10. **For every kind: `tools/hollow_devices_gallery.mjs:248` still has `const H = 128`** while the world is 192 high: no device is drawn in any sheet ("drawn: 0.00 %"). Fix: `const H = 192`. Same line in the devkit's
    `demo/look/_device.mjs:23` (crash: "reading 'mid'") and `demo/client/check.mjs:28`; `demo/look/_mods.py` must also take the folders weapons, android, kit along. I ran all of them so in private copies.
11. **test_hollow_people.py, "the crowd's figure within 2 cm of the live woman"** is red for EVERY kind on factory-next 3076f61c (arbour's stub 177 mm shoulderR at 1.86 m, yoke 129, murmur 181, lexicon 182, mimic 181): the merge of main changed
    the live model or standins.js, not the poses (all green on be88ae38). standins.js / person.js, not a kind's file.
12. **test_hollow_controls_fuzz.py S4** fails for any kind the stand-in plan does not place ("the twin world offers verbs to judge (0)"; carillon too). Fix in `twin_world`: `HS.device(H, hive, kd)` with a woman held out for each asked kind that is missing.
    Proven for mimic in a private copy so: 4 verbs, 0 worse, all green.
13. Red on the merged tree and not mimic's: test_hollow_cantor2 F2 (ganglion, murmur, yoke), test_hollow_chores (ganglion `_` 1.622 m, the cradle's long skirt, the maw's collect 52 mm).
