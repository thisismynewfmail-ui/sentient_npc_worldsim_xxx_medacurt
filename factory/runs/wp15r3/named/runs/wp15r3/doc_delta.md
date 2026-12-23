# WP15R3 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp15r3`. Written against the docs of factory-next be88ae38, where WP-15's own delta is already in: every old
text below was checked to stand there once. `docs/hollow.md` (two edits), `docs/testing.md` (one edit).

## 1. `docs/hollow.md`, `### Logistics v2`, the bullet **Looting it.**

### 1a. A vault the mirror cannot read (new behaviour)

Old:

```
  nothing booked - and put right. Far from the Vault Hall nothing is read or written (one last reading as the player
  leaves). `Logistics.after_beat(hive)`, called right after a hive's beat, pays what is owed and writes a stale chest
```

New:

```
  nothing booked - and put right. A vault whose chunk is not loaded is not read, and what it offered counts for nothing
  until it is: it is read, and written over if stale, at the first tick after its chunk loads. Far from the Vault Hall
  nothing is read or written (one last reading as the player leaves).
  `Logistics.after_beat(hive)`, called right after a hive's beat, pays what is owed and writes a stale chest
```

### 1b. A hoard thing cannot be owed (missing today) - a bullet of its own

After (the end of the same bullet):

```
  still can be: it is owed).
```

add:

```
* **A hoard thing cannot be owed**: it has an identity. One that another hand takes (`take(hive, "bait")`, the Cantor's
  lure, in the hive's beat) while a chest still offers it, or before the player's own take of it is booked, is gone
  twice. For a chest held open at a tick `after_beat` closes the window for whatever the beat takes. For a chest
  opened, emptied and shut within one batch of messages, and for a vault broken open, it lasts until the next pass (up
  to 5 real s), `after_beat` or not. Closing those needs the take booked as it is made: `mirror(hive)` run before the
  player's move on an open vault (the chest then offers only what is there) and after it (the take is booked), and once
  more when a vault is broken (`HollowManager.on_block_broken`: a broken block does not pass through interact).
```

If `runs/wp15r3/handoff_hoard_identity.patch` is in by then, end the bullet instead with: "`interact.inv_op` runs
`mirror(hive)` before and after a move on an open vault, the manager runs `after_beat` after every beat and the mirror
when a vault is broken, so none of this happens."

## 2. `docs/testing.md`

Anchor: `## The suite`, the row for `tests/test_hollow_logistics.py` (WP-15's text).

Old (inside the row):

```
a fallen stock written at the next tick, a care reserve that rises with the chest held open or opened later, a gift shown once, a take and a shut chest within a tick); what a take outran owed and paid (the race in the game's tick order, the same with after_beat, a scripted client racing every pass, lumen owed paid only above the care reserve);
```

New:

```
a fallen stock written at the next tick - every stock the chests show, one at a time -, a vault whose chunk is not loaded counted for nothing and read as soon as it loads, a care reserve that rises with the chest held open, opened later or in the beat, a gift shown once, a take and a shut chest within a tick); what a take outran owed and paid (the race in the game's tick order, two kinds of stone in it, one stock stuck under its reserve beside two paid, ten kinds of thing the router had banked, the same with after_beat, a scripted client racing every pass, lumen owed paid only above the care reserve); a hoard thing handed out once with after_beat, with the mirror run round the player's move, or as a vault is broken open;
```
