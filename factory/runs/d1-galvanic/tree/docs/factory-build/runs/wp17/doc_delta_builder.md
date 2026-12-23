# WP-17 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp17`. These deltas build on WP-05's (`runs/wp05/doc_delta.md`): apply WP-05's first - its Files row
names `background.py` among the stubs and its subsection "The factory's ledger (economy.py, beat2.py)" is the anchor
of 1b.

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, WP-05's row for the stubs)

Old (WP-05's row):

```
| `growth.py`, `background.py`, `ambient.py`, `social.py` | repair and growth, the background cursor and moves, the ambient record, social life - stubs the beat already calls (filled by later packages) |
```

New (two rows):

```
| `background.py` | a v2 hive at little cost by the same rules: the cadence tiers (near / far / remote), the device-work cursor, the I/O queue, pending moves out of the world and the `moves` message (economy_minds.md 9) |
| `growth.py`, `ambient.py`, `social.py` | repair and growth, the ambient record, social life - stubs the beat already calls (filled by later packages) |
```

### 1b. A new subsection (anchor: under `## Server internals`, after WP-05's `### The factory's ledger (economy.py, beat2.py) - v2 hives`)

```
### The background (background.py) - v2 hives

A far or remote hive runs the same rules as a near one, in closed form, so the hive the player comes back to has
lived its days (its stocks, its machines, the women's bodies, their moves); the tiers change how often and how much at
once, never what happens.

* **Tiers** (`background.tier(H, hive)`): near - the player within the hive's `bounds` + 60 blocks (horizontally; the
  decks below count); far - within 1,000 blocks; remote - beyond.  A beat every ~1 real s near, 20 clock s far,
  120 clock s remote (`EVERY`, `due(H, hive, now, last)` for the manager's loop); the Cantor then decides every 30 / 40
  / 120 clock s.  The ambient record runs near only (`ambient_on`); social life is full near, its background form far,
  off remote - rumours and plans frozen (`social_mode`).
* **The cursor** (`background.cursor`, the beat's step 3): a round-robin slice of ceil(N x dtc / 20 s) devices in the
  order of their ids (`hive["_cur"]`) - about N/20 a near beat, all of them a far or remote beat.  Each device is worked
  over its own time since `dev["wt"]` (at most a game day): the kind's `work`, then each occupant out of the world her
  kind's `bg` on her own clock (`dev["ws"]` when she arrived, left the world or waits for a move).  A turn longer than
  20 s of a device holding someone is worked in up to 3 steps (a remote beat: 3 x 40 s), so a kind's own decisions on
  her are taken at close to the near granularity.  A failing woman mending in a Hush Cradle has her record read and
  written through the I/O queue.  The economy's settle-scoped cache is held over the turn, so a kind's `ECO.put` does
  not walk every device for the caps; a kind passes its own occupancy to `ECO.made` (`background.occ_of(H, dev)`).
* **Pending moves** (`background.move(H, hive, nid, to, why, prio, fb)`; `hive["moves"]`, at most 64, one a captive):
  out of the world a move has legs (LAYOUT's router where the hive has its graph, else 1 clock s a block walked and
  30 s a deck crossed at the column), an ETA (their sum) and its target slot reserved (`dev["res"][slot] = nid`; nobody
  else's move gets it).  It lands at the start of the first cursor at or after its ETA: her old place and her new one
  are worked to the ETA first, then `put_record` moves her (her old place released in the same step), her new place's
  clock for her starting at the ETA - her body's time is exact at every tier.  In the world it is an order for a Keeper
  (5.8: a higher prio replaces a lower one).  A woman who comes into the world before her move lands gets an order with
  the legs she has left, the slot still reserved for it.  An order for a woman who has left the world becomes a pending
  move.  A move never lands on a broken device, a slot someone else holds, or a dark deck: its fallback kinds, else it
  is dropped and she stays where she is.  Only an adult woman who is the hive's captive is ever moved (target_ok); a
  failing one only to recovery or a passage.
* **The I/O queue** (`background.io`): record loads and writes from the background - at most 4 loads and 4 writes a hive
  a beat, shared by the moves that land and the queued operations (by priority, then age, a key once).
  `io_moves(H, hive)` is the allocator's bg budget a decision (at most 6: what the beats until the next decision can
  land).
* **The `moves` message** (`background.moves_msg(H, hive)`, sent by the manager): `{t: 'hollow', kind: 'moves', hive,
  list: [{nid, lk, legs: [{from, to, deck, t0, t1}]}]}` - the legs still to walk on the player's deck within 72 m of her,
  of the women out of the world (`lk`: her look from the index's cache); None when there are none.  The browser draws
  them as stand-ins walking their legs (audit 2 #5).
* `on_return(H, nid, now)` brings her clock out of the world up to now as she comes into the world (before the device's
  catch_up); `left_world(H, nid, now)` starts it again when she leaves it.
```

## 2. `docs/testing.md`

### 2a. The suite table (anchor: `## The suite`, after WP-05's row for `tests/hivetwin.py --self-test`)

New row:

```
| `python tests/test_hollow_background.py` | ~10 s | the background on stand-ins: the tiers (near +60 blocks, far 1,000, remote beyond), their cadences and switches, the cursor's slices (every device within 20 clock s, growth picked up); a game day of 1 s slices = every device every beat within 1 % (266 values); one hive near, far and remote over a game day with five moves - the same stocks, outputs and bodies (1 %; the power ledger within 0.05 remote: it reads the beat before), the same women in the same places, every move at its first beat after its ETA, the remote hive not frozen; the I/O queue (at most 4 loads and 4 writes a beat, counted on the records; reserved slots; priority; a failing woman's mending queued); pending moves (the ETA from the legs, her body's clock back to back across a move, an order when she comes into the world first, 5.8's prio rule, a minor, a man, the dead, the failing refused, never onto a dark deck, orders adopted); the moves message; a save and reload mid-move (and junk in the saved fields); three one-day remote steps with every held woman brought back past no stop, care kept on the reserve at both step sizes; the near beat of a 267-device stand-in hive <= 3 ms mean, <= 8 ms max (the far beat <= 12 ms max) |
```

## 3. Notes for the closer (not docs)

* `docs/hollow.md`'s Persistence section may add: a v2 hive saves `hive["moves"]`, `hive["_cur"]` and, per device,
  `wt`, `ws`, `res`; the I/O queue is runtime only (the due moves land again after a reload).
