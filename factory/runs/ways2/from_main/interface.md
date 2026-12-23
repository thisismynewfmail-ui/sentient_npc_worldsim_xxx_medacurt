# WAYS2: what the living server fixes (read this first; changes are written at the TOP)

## 1. Numbers design 3.2 / 3.3 leaves open (ways1, ways3, ways4: take these, or tell me yours and ways.py follows ways_path.py)
All in 32 bits (`M = 0xFFFFFFFF`), `i` = the way's index in `plan["ways"]`, `k` = the slot:

    mix32(i, k):  h = ((i * 0x9E3779B1) & M) ^ (((k + 1) * 0x85EBCA6B) & M)
                  h ^= h >> 16;  h = (h * 0xC2B2AE35) & M;  h ^= h >> 13;  h = (h * 0x27D4EB2F) & M;  h ^= h >> 16
    gap      = h % 9 == 0                          no rack at all
    empties  = ((h >> 12) & 0xFF) % 7 == 0         a rack of dark vessels, whatever the stock
    resource = the mix entry holding (h & 0xFFF) % (sum of the weights), weights counted up in the order of `mix`
    u        = (h >> 20) / 4096
    n        = floor(N * clamp((q * 1.15 - u) * 3 + 0.5, 0, 1) + 0.5),  0 when q == 0;  q = message q / 20
    N        = haem 8, ichor 8, gel 6, serum 12, clotsilk 10, silk 6, plates 8, lumen 6, gems 12, geodes 6, salt 6, resin 8,
               bloom 8, designs 10, tools 6, medicine 8, food 6, crowns 6, hoard 6; anything else 8

`ways.py` takes `mix32` from `ways_path.py` when that module exists. (`(i, k)` as in the design.)
`hoard` is allowed in a `mix`: the things taken from people.

## 2. The message `{"t": "hollow", "kind": "ways", "hive", "w", "q", "ride"}`
* `w` holds only the ways that changed since the last message; every way at the resync (15 s), after the plan message, and at a join.
  A way missing from `w` has NOT changed. A full state too long for 1.5 KB comes in two or three messages, half a second apart.
* `S` is modulo the way's `len`: compare modulo `len`. `v0` is the speed at the moment of sending, `v1` the target, `tau` seconds.
  Speeds and tau are in REAL seconds (the admin's clock multiplier and a paused clock are already in them).
* `st`: `run`, `slow`, `halt`, `jam`, `cut`. A way with `run` and `v1` 0 stands because the shaft is too slow (torque < 0.3).
* `ride` is always the whole list (at most 18, the nearest to the player): `[way, slot, res, n, load, drop]`. The two last are
  additions: metres until the slot reaches the loading station (0: aboard) and the dropping one. Before `load` is 0 the slot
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
