# Halls A (surfaces, light): the iterations

## Where it stands (newest first; whoever goes on starts here)

- **23:52 UTC, after the second pause.** New base be88ae38 merged into `fp/halls-a` (signed merge, both sides kept in test_placement.py, entities.js, world.js; compiles: 16 programs). Before it, a commit of its own: `moodUp` reaches 10 m
  (the rails hang at 5 to 9.35 m), twice as strong, paler, with an edge of light; architecture is to take 0.15 of it (`mUp = 0.15;`, B's branch). Going on: the bones and marks of design/dark.md in the painted reliefs; one last look at racks, belts, lifts, hoppers in every hall
  (`tools/movers.mjs`, `tools/reads.py`); the open halls; tests on the new base; rationale.md; final message by about 01:20.
- **13:05 UTC, after the machine's stop.** Branch `fp/halls-a` (worktree art-h1), on factory-next 90af7d5a, three signed commits: 004548c6 surfaces, 6252dfb8 light and air, 2c8789b2 the lamps' pools. `patch.diff` = the same against
  90af7d5a (`patch_base.txt`). Nothing uncommitted. Compiles (16 programs, GL error 0).
  Done before the stop: 9 iterations, 8 halls of the final before/after set (`out/halls-a/after/`, `pairs_a1.jpg`, `pairs_a2.jpg`), the racks' light measured (`uplight_s11.txt`).
  Next: (1) real rails and racks (ways1's fixture, ways3's `ways.js`) in every hall's light: rails, belts, lifts, hoppers must read at first sight; (2) the other 8 halls, v1, town by hash, low power, dead, Bright Night, fog off, shimmer;
  (3) tests on the new base (test_signs' browser half never finished: give it 1700 s); (4) rationale.md's numbers and weak points; (5) the final message.
  The stop killed my queue: `out/halls-a/work.txt` lists what was still to draw (lines not in `claims/`); `tools/batch.sh` with a file whose first line is `@work` takes them up.

## The iterations

All pictures under `/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/`; drawn by the game's own client in Node on Mesa (tools/README.md). Luma: screen bytes, Rec. 709.

| It. | What changed | Pictures | Verdict |
|---|---|---|---|
| 0 | today's hive | `before/`, `before_v1/`, `town_base/` | bamboo and planks; one green for every hall; black walls, white lamp discs with a straight cut |
| tiles 1-4 | relief painter (`hiveShade`), vertebral bone, ribbed cable chitin, plates | `tiles_1..4.png` | right direction; bone wall an even pinstripe, plates flat noise far off (the coordinator's note) |
| tiles 5-7 | great paintings: reliefs of 2 x 4, 4 x 4, 1 x 4 blocks cut into tiles, picked by world position | `tiles_5..7.png` | no grid at any distance; broken and fused vertebrae every few metres |
| 1 | tiles and mesher in the game | `i1/`, `i1h/`, `i1v1/` | walls a leap; too dark without moods; flesh reads as single red cells |
| 2 | mood volume, coloured air, lamp-pool fix, people and halos in the hall's colour | `i2/`, `i2h/`, `dev2/` | each hall its own place, doors glow of the next; fill too flat, blacks not black, green lamp collars everywhere, warm floors read as wood |
| 3 | two hues a hall (lamps against fill), steep pools, vaults sinking into the dark, shoulder instead of white, pinned hide, new deck, spines along beams, halos by hall | `i3/`, `i3h/`, `i3v1/`, `shim/` | coil, racks, throat right; corridors and hub a touch dark, brass reads olive, the Paddock's daylight does not show, stairs' sides read as wicker |
| 4 | daylight pools, dim light up a quarter, brass and amber pulled apart, corridors up, polished deck (dark, glossy edges), finely ridged stair bands, vein as a spine of light, its halo on the wall | `i4/`, `i4h/` | stairs and ramp right at last, coil wall holds over 40 m, veins stand on their wall; the Lavage lane's bone reads as wood, the Mill Hall olive, doors at deck ends too dark, the Paddock's sun does not show |
| 5 | chitin loses half its green, bone its yellow; palette retuned (haze, brass, amber); a door's surroundings lifted; daylight as a pool of its own (`moodSky`) | `i5/`, `i5h/`, `i5v1/` | colours are the halls' own now; the Paddock's light stands on the floor; the Shelf Wards' aisle dull |
| 6 | the light shaft takes the Paddock's mood; 21 further halls looked at one by one | `i6/`, `i6r/`, `dev5/` | every hall its own place, luma 0.081 to 0.174; the Shelf Wards still want their glowing niches |
| 7 | niches glow of themselves, paler mist in the aisle, dust obeys the particles setting | `web_s7` | seen together with 8 |
| 8 | the coordinator's note on racks overhead: light between lamps and vault (`moodUp`), the Yard's mood, plain moods for halls without a name | `rk7/` (before), `rk8/`, `rk8own/`, `mix8/`, `yard/`, then `after*/` | (below) |
