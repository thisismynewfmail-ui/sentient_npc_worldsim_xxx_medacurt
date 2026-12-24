# WAYS3: repair

All ten code findings of the verdict were real; nine are fixed and proven, and the tenth (the halls' sight) is a fail-soft call that cannot work yet, because the halls' Sight has no such function. The eleventh was the branch state, already put right. The browser now has the server's paths, slots and vessel counts exactly: on a scratch merge with ways1, ways2 and ways4, 2921 slots of three real hives agree, none wrong. The stopped agent had committed most of this (f500f70e, 276e6858, 626ba388). I finished its open work (crane, hoist crates, vessel table), merged the newest factory-next, and fixed three faults found on the way. Head is 337d8cd0, not pushed.

## Commits
- c13a6596 The crane runs, the hoist's crates fit their shaft, a rack holds what the server counts
- 52746b4c Merge branch 'factory-next' into fp/ways3 (3076f61c)
- e142bd3e The racks read their walls at the world's own height
- 337d8cd0 Nothing of the racks is drawn inside out; the gallery looks at the crane and gives the racks back

## Acceptance
- **test_hollow_ways_client.py --timing on fp/ways3 (timed lane)**: pass, 79 judge checks; 0.25 ms at the 95th percentile with 227 racks, in Node
- **The same suite on fp/ways3 + ways1 + ways2 + ways4 (scratch merge)**: pass: ways_vectors.json exact (6 paths, 156 points, 144 slots, 6 mixes); small labor 838, medium harvest 1095 and large choir 988 slots, 0 wrong; vessel table equal to ways2's
- **test_hollow_movers_client.py on the same scratch merge**: pass
- **Budgets on the judge's 26 views**: racks 14 draws of 14, 150,590 triangles of 160,000; rails 5 draws where a wheel is in view, against 4 in the design
- **words, shaders, standins, factory_client, devices, decks**: pass after the merge, but before the last commit; words was run again on 337d8cd0
- **Pictures from the real medium hive**: all thirteen read by me; hoist, wheel, crane, loads and film again after the last fixes. Folders out/ways3/r2 and r3
- **Ownership, signatures, tree**: owncheck CLEAN (9 files), 4 of 4 commits signed, tree clean

## Deviations
Rails and hatches take a fifth draw where a hoist's or a ring's wheel is in view, and one gallery view on the real plan took six; the design says four. The racks do not use the halls' sight yet. dark.md says push at once, this task says never push: I did not push.

## Notes
FINDINGS. 1 corner rounding, 2 mix32 and slot rule, 3 the judge's vectors: fixed (f500f70e, 276e6858), proven on the vectors and on real hives; the judge fails if the vectors are missing once ways_path.py is there. 4 ring, rack size, merge: ring v1.1 laid, near rack 0.79 x 1.01 m, foot 2.04 m under the rail; newest factory-next merged. 5 return wheels: drawn and turning with the racks. 6 light: goods hung in sight move it at most 0.024 a frame. 7 backwards: 0 frames backwards at 0.4, 2.9 and halted corrections; a halted line drawn too far on is put right only when unseen. 8 vessels: ways2 had changed its table to ways3's first one meanwhile, so I took its present table. 9 halls' sight: asked fail-soft, but the halls' Sight works by rooms and has no such call; in later.md. 10 forgotten hive: its racks go. 11 branch state: was already right.

FOUND ON THE WAY. (a) ways.js read chunks as 128 high; the world is 192 since the merge, so racks and wheels would have been wrongly hidden. Now the world's own height; putting 128 back turns the judge red. (b) The return wheel's claw, the hoist's arms and the crane's claws had mirrored matrices and were lit from behind, glaring white; a new check was red in three sections, now green. (c) The hoist's crates reached 0.59 m over their line where 0.50 is free; now 0.494 (red before, green after). Also, the gallery's film and timing after the loads sheet showed no racks; fixed.

FOR THE MERGE. Two small conflicts, with the resolution in interface.md: docs/hollow-kinds/ways.md with ways2, web/js/hollow/index.js with ways4. Until ways1 and ways2 are in factory-next the game itself shows no racks.

NOT DONE. Nobody has listened to the sounds, and I did not run the browser against a living server: real plans and the server's own slot functions were compared, not a played session. Open minors are in later.md.
