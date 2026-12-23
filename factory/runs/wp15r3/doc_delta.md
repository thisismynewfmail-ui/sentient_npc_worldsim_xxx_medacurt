# WP15R3 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp15r3`. Apply AFTER `runs/wp15/doc_delta.md`: the old texts below are texts that delta adds (its 1c and
2a). If WP-15's delta is not applied yet, put the new texts straight into it. Two shared docs: `docs/hollow.md` (two
edits, one of them a correction of a claim that was too strong) and `docs/testing.md` (one edit).

## 1. `docs/hollow.md`

Anchor for both: `### Logistics v2 (logistics.py) - v2 hives`, the bullet **The Vault Hall mirror.**

### 1a. A vault the mirror cannot read (new behaviour)

Old:

```
  mirror writes (a junk save) is taken as what the chest holds - nothing booked - and put right.  Far from the Vault
  Hall nothing is read or written (one last reading as the player leaves).
```

New:

```
  mirror writes (a junk save) is taken as what the chest holds - nothing booked - and put right.  A vault whose chunk
  is not loaded is not read, and what it offered counts for nothing until it is: it is read, and written over if stale,
  at the first tick after its chunk loads.  Far from the Vault Hall nothing is read or written (one last reading as the
  player leaves).
```

### 1b. What `after_beat` closes and what it does not (CORRECTION: "the beat's draws never race a take" is not true of a take made before the beat and not booked yet, nor of a hoard thing)

Old:

```
  `Logistics.after_beat(hive)`, called right
  after a hive's beat, pays what is owed and writes a stale chest over at once, so the beat's draws never race a take.
```

New (the end of that bullet, and a bullet of its own after it):

```
  `Logistics.after_beat(hive)`, called right
  after a hive's beat, pays what is owed and writes a stale chest over at once, so no take made after it is outrun by
  that beat's draws; a take made before the beat and not booked yet can still be - it is owed.
* **A hoard thing cannot be owed**: it has an identity.  One that another hand takes (`take(hive, "bait")`, the
  Cantor's lure, in the hive's beat) while a chest still offers it, or before the player's own take of it is booked, is
  gone twice.  For a chest held open at a tick the window is one tick, and `after_beat` closes it for whatever the beat
  takes.  For a chest opened, emptied and shut within one batch of messages, and for a vault broken open, it lasts
  until the next pass (up to 5 real s), `after_beat` or not.  Closing those needs the take booked as it is made:
  `mirror(hive)` run before the player's move on an open vault (the chest then offers only what is there) and after it
  (the take is booked), and once more when a vault is broken (`HollowManager.on_block_broken`: a broken block does not
  pass through interact).
```

If the hook round the move is in by then (interact.py; the hand-off in `runs/wp15r3/report.md`), end the new bullet
instead with: "`interact.inv_op` runs `mirror(hive)` before and after a move on an open vault, and the manager runs it
when a vault is broken, so none of this happens."

## 2. `docs/testing.md`

Anchor: `## The suite`, the row for `tests/test_hollow_logistics.py` (WP-15's delta 2a).

Old (inside the row):

```
a fallen stock written at the next tick, a care reserve that rises with the chest held open or opened later, a gift shown once, a take and a shut chest within a tick); what a take outran owed and paid (the race in the game's tick order, the same with after_beat, a scripted client racing every pass, lumen owed paid only above the care reserve);
```

New:

```
a fallen stock written at the next tick - every stock the chests show, one at a time -, a vault whose chunk is not loaded counted for nothing and read as soon as it loads, a care reserve that rises with the chest held open, opened later or in the beat, a gift shown once, a take and a shut chest within a tick); what a take outran owed and paid (the race in the game's tick order, two kinds of stone in it, one stock stuck under its reserve beside two paid, ten kinds of thing the router had banked, the same with after_beat, a scripted client racing every pass, lumen owed paid only above the care reserve); a hoard thing handed out once with after_beat, with the mirror run round the player's move, or as a vault is broken open;
```
