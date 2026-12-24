# WAYS2: what the living server fixes (read this first; changes are written at the TOP)

## 0. Dec 23, 13:0x UTC: ways2's repair. What it settles; this stands over everything below
1. **The path, mix32 and the slot rule are ways1's `ways_path.py`, whole.** ways2's own proposals are withdrawn. `ways.py` uses that module as soon as it is in
   the tree; until then it holds a port of it (checked against ways1's vectors and fixtures).
2. **Vessels a full rack holds (N): ways3's table** (its geometry is what the player sees). ways2 gave up its own numbers; ways3 please keep yours:
   haem 9, ichor 9, serum 9, clotsilk 9, silk 6, plates 6, lumen 12, gems 6, geodes 6, salt 9, resin 9, gel 9, bloom 9, designs 6, tools 6, medicine 6,
   food 6, water 9, crowns 6, hoard 6; anything else 9.
3. **For ways1**: by the shared rule a store with NOTHING in it (q 0) still shows up to half-full racks where u < 1/6 (its own vectors: slot 0,1 at q 0 shows
   2 of 8). A line `n = 0 when q == 0` in `ways_path.slot` (and the vectors, and ways_math.js) would make an empty store look empty. ways2 follows whatever that module says.
4. `load_of` has one more field, **`free`**: how many of the `n` vessels a hand may take now (0 where a care reserve keeps them, or the store is empty). Offer "take" and
   "tip" by `free`, not by `n`. A rack of tools gives copper hammers, as food gives bread and medicine splints.
5. **`ride` rows**: `load` > 0 now also for a hoist's crate that waits for its bucket (it is not aboard, `load_of` / `take` / `tip` do not see it). `load` 0 means aboard, always.
6. A way that is cut or gone lays what it carried in a gullet: a tray's goods in the deck's they were going to, a crate of the hoist and a parcel in the deck's they came from.
   A parcel that did not come is not in `sent`.
7. `slow` on a way the hive halted, and any act on a cut way, answer False. A hand's halt undone gives the way back as the hive had it (slowed, if it was).

## 1. Numbers design 3.2 / 3.3 leaves open
`ways_path.py` (ways1) and the table in 0.2. `hoard` is allowed in a `mix`: the things taken from people.

## 2. The message `{"t": "hollow", "kind": "ways", "hive", "w", "q", "ride"}`
* `w` holds only the ways that changed since the last message; every way at the resync (15 s), after the plan message, and at a join.
  A way missing from `w` has NOT changed. A full state too long for 1.5 KB comes in two or three messages, half a second apart.
* `S` is modulo the way's `len`: compare modulo `len`. `v0` is the speed at the moment of sending, `v1` the target, `tau` seconds.
  Speeds and tau are in REAL seconds (the admin's clock multiplier and a paused clock are already in them).
* `st`: `run`, `slow`, `halt`, `jam`, `cut`. A way with `run` and `v1` 0 stands because the shaft is too slow (torque < 0.3).
* `ride` is always the whole list (at most 18, the nearest to the player): `[way, slot, res, n, load, drop]`. The two last are
  additions: metres until the slot reaches the loading station (0: aboard, goods hang there) and the dropping one. Before `load` is 0 the slot
  shows its own store; the arm has `load / v` seconds. From then on the slot shows exactly `n` vessels of `res`, whatever 1. says.
  `drop` 0 and `n` smaller than the store's: somebody has taken vessels from that rack (it is filled again after a lap).

## 3. What the plan must say (ways1)
* A machine's product rides when its way has a station `do` load / both with `dev` = "orrery:3" (the plan's id), and, further along, a
  station `do` drop / both with `dev` None whose `res` is empty or holds the product. That drop is the deck's gullet (deck 1: the
  Vault Hall). Without such a drop the machine keeps today's path.
* The hoist (`m` "hoist"): a load station with `dev` None on deck 2 and on deck 3, a drop station with `dev` None on deck 1. A station's
  deck is read from the height of its `p`.
* `arm` "hand" = a Drone hangs the goods there (chore `rack`) while the player can see it.
* `stand` = where a Wright or a Drone stands to work at the station. A way without any `stand` is mended only out of sight.

## 4. Doors (`from . import ways as WAYS`; none raises; a v1 hive or a hive without ways: the neutral answer)
As design section 10, and: `slot_at(hive, way, s)`, `cut(H, hive, way, by, why)`, `tip(H, hive, way, slot, by)`,
`missort(H, hive, way, by, hours)`, `need(hive)`, `jobs(H, hive, caste, now)`, `do_job(H, hive, job, by, now, **kw)`, `CHORES`,
`hall_of(hive, way)` (the halls it passes, in order).

## 5. For whoever merges fp/wp23 (chores.py): `runs/ways2/chores_seam.patch`
`chores.py` is not in factory-next, so its hunk could not be committed on fp/ways2. Apply the patch (`git apply`) once fp/wp23
and fp/ways2 are together. Tried on fp/wp23 at 344ad5cc merged with fp/ways2: section W11 of tests/test_hollow_transit.py and
tests/test_hollow_chores.py pass. It adds the jobs `unjam`, `grease` and `rack` with `dev` None (kw `way`, `tray`, `cell`),
their two WHY entries, and `_tray_waits` asks `ways.serves`. Without the patch the game still runs: near the player nobody
walks to a jam, which then stands until the player is out of sight for a game hour; a "hand" station waits one game hour.

## 6. For ways5 / ways6 (kinds of the Works)
`stacks`, `decanter`, `sorter`, `hoist` are read by kind key: `mult(hive, "cap:<stock>")` (already in economy._caps, follows the
broken flag), `mult(hive, "sort")`; a broken or stopped `hoist` device stops the lift and the capsules take everything.
