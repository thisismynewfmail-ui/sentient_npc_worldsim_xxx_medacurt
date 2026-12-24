# Halls C (the great spaces): working notes

**Where I stand (Dec 24, 00:05 UTC, newest first)** - worktree `art-h3` on branch **fp/halls-c** (= 25e0d585 + `bb086f9b` crown, cords, mist clear of the machines, the ring's fanned ribs + the merge of factory-next be88ae38, signed).
Plan of this stretch (coordinator 23:50; design/dark.md is binding): 1. `halls_bones.js` (skull, hand, arm, cage, long bone, mask) - 2. the column's piers become bearers: 24 giants of bone who carry the landings - 3. the Catacomb's walls of skulls and long bones, the
Choir's open jaws, the Paddock's arms that reach for the daylight, masks under the chitin of the throats - 4. the Yard (`yard`) on a mock room - 5. thrift: judge on every size, low level - 6. rationale.md, patch.diff, sheets, final message. Small wishes: later.md.
`mix.py` now takes the branches fp/halls-a, fp/halls-b, fp/ways3 (LIVE=A,B: their worktrees as they stand).

**Before (13:08 UTC)** - worktree `art-h3`, detached, on factory-next 90af7d5a; my commits on it (signed):
1. `90823e00` halls_great.js (all great spaces) - 2. `4adce052` conduits.js, OPTIONAL (ringed trachea, laced sinew between the climbing mains; WP-25's file) - 3. `25e0d585` the ring round the real rails.
Done since the stop: the ring reads the plan's rails (`h.ways`): its middle line from the metres of rail at each radius, cables strung from haunch to haunch (`strung`: no loose ends), a bearing over each return wheel.
Running: true pictures `i6a` (F/out/halls-c/i6a, with the real racks of ways3 and the rails of ways1's step 1).
Next: read i6a; judge of every size (`judge.sh`); thrift in the landings (they reach the 200 k line); the Yard (`yard` in GREAT) on a mock room, then on ways1's box; rationale.md; final message.

**How to run things** (all from anywhere): `mix.py <out>` puts one web folder together (my worktree + A's newest snapshot + B's live files + ways3's racks from branch fp/ways3, and `P.ways` in decks.js until ways3 mends it);
`peek.sh <shots> <halls> [--racks --log --why --mains --size WxH --low]` a software preview in 10-20 s without a queue (data: T's `ways_medium`); `SIZE=ways go.sh <name> '<shots>' --halls all --size 800x450` true pictures through hrun
(places: `hv_ways` = T's hive with the rails, made by `from_t.py`; `hv_medium|large|small` = without); `judge.sh [ways_medium|small|large] [--low]` T's judge on my halls (`HALLS=all` everybody's); `shots.json` the cameras in local metres.

Module: `web/js/hollow/halls_great.js` (worktree art-h3), patch `patch.diff` (against f43b66c). Optional second patch: `conduits_trunk.diff` (WP-25's conduits.js: the
trachea in the column and the flat red webs between the climbing mains). Built on explorer B's core (halls_core.js, halls.js) - `mix.sh` puts A's last
snapshot, B's live hub and mine into one web folder; `go.sh <name> <shots>` draws; `judge.sh <size>` runs the test author's judge on my halls; `slice.py` prints planes of voxels.

## Rounds
- i0 before. i1 ring of ribs, balustrades, cable stays. i2 crown, boss, trunk of the trachea. i3 glow, mist, collar.
- i4 first look at every other great space (11:07): the vaulted ways, the Crown's pipes, the Bell-Well's cage and the Paddock's socket work at once. Bad: every rib was a wavy
  sausage (a sine along the limb), ribs cut off in mid air where a main passes, no frames in the vestibule and the lower ramp (their walls stand elsewhere than the plan's box says),
  the wards' pipes like planks, white pipes in the Crown, a painted red board in the well (conduits.js: webbing without any sag, 22 m tall).
- i5: ribs are barrels with narrow grooves and a keeled section (RIB), vertebrae threaded on them; an arch stands whole or not at all; thin mains may be clasped (only the capsules' line keeps its
  room); cords of light along the tips of the piers' processes from the boss to the deepest floor; the webs laced sinew.
- i6 (12:00-13:05): landings' edge: the slanted sides had never had a collar (refused in silence by the mask: always look at `--log`), now a beam under the floor outside the rail's line; shelf catwalks with a fascia, a roll of bone and
  a line of light; the ring rebuilt for the two rails (legs flat on the blocks, haunches, saddles over the rails, a comb of bone between the two streams with a glowing foot and the thread of light); strands of the webs end inside the mains.
