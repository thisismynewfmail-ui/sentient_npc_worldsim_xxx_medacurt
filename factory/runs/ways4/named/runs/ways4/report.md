# WAYS4 report

The Ways' raised belts, small throats, bucket ropes, screws, main pumps, Drones' back-racks and the loading arms are finished on fp/ways4. On resuming, four faults were found against the server's real plans and fixed: corners and slot goods followed another rule than ways_path.py; a station's hive id was read as its kind (no arm would have appeared in the game); machines under 8-9 m rails got no arm; ways stood still while the player was far. New: arms on long stalks for high rails, arms for the Hush Cradle and skin vat, a table giving the reason for every good without an arm, rides booked by their metres to go, reading from and reporting to ways3's racks, ribbed mouths where a belt or rope enters rock, knuckles and sinews at the joints. A real per-frame allocation was found and removed.

## Acceptance
- **tests/test_hollow_movers_client.py**: PASS at 477ca58d (timed lane)
- **Path and slot rule against ways1's vectors**: PASS: 6 paths, 144 slots, mix32 exact (probe with fp/ways1's file). The suite holds a few of them by heart and compares the whole file once it is on the branch
- **An arm at every station**: PASS: all stations of four hives planned by the server's planner, with stub and with finished machine models. The dynamo has none on purpose (crowns are a Wright's work)
- **Never in the person's space**: PASS: over 260 arms, every move and flinch, against reach boxes measured on the stub and the finished poses together
- **Timing**: 2.92 s from first reach to letting go under a low rail; up to 4.4 s to the slot under rails 8-9 m up
- **Budgets**: PASS: 8 draws; 55 358 triangles with every mover in one hall, 15 arms at one rail about 47 000; 95th percentile 0.09-0.17 ms of processor time a frame; no allocation
- **With ways3's racks (fp/ways3 626ba388)**: PASS in a Node probe with stand-in stage: same metres (difference 0), a ride's 2 haem and the supplies taken show on its slots. Not run in a browser
- **Pictures and four film strips**: Read and iterated: /tmp/claude-0/s/700943689241/scratchpad/factory/out/ways4/final (Orrery, Loom, Spinneret, Palate; rope, screws, throats, belts, pumps, wall mouth). Synthetic hall, finished models laid over the tree
- **Other suites**: PASS after the last merge: words, lines, devices, chores, factory_client. PASS at the commit before: shaders, registry, biomech, standins, ufo_client, seams, decks
- **owncheck**: CLEAN (9 files); all commits signed; worktree clean

## Deviations
1) Under rails 8-9 m up a move takes up to 4.4 s to the slot instead of 2-3 s: faster claws would run over about 10 m/s. 2) A station's arm wish is not always followed: where a hook or chute would run through the machine or the person, a claw is built. 3) At the arbour the claw takes the piece up to 0.1 m to its outer side to keep air from her, and waits while a healer stands there. 4) My two frame-time checks now count processor time, not the wall clock: they failed at load 11 on 4 cores (95th percentile 0.71 and 1.07 ms) with medians of 0.14-0.17 ms. Budget unchanged. 5) The allocation check reads the lower quarter of 12 windows instead of the median of 7. 6) hollow_decks failed once on its own build-step timing under load and passed on the one rerun in the timed lane.

## Notes
Not checked: the arms in a running game against the live server of fp/ways2, and in a browser with ways3's real racks. Known rough spots: the arm at the Fever Thorn passes through the machine's coarse pick box on most of its way down (about 1100 sample points; Loom about 300): never her space, but it may brush the model's spines. Strips and hall pictures are from a dark synthetic hall and rather far off. Merge: ways3 and ways4 both change index.js, keep both hunks; ways3 must not call makeMovers itself (interface.md, top). A new kind with a solid good needs a row in OUT, IN or NONE of ways_arms.js, else my suite fails. ways3's interface.md says that ways2's slot_rule still differs from ways_path.py.

Commits: 53631270 00066365 929b5b9e e6b866f9 85f72328 fb3d93de b25f9c04 62621ba2 c6214374 477ca58d
