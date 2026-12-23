# WP-ECONZ doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder or the repairer

(Updated by the repair after the verifier's FAIL: SHED's way back up, the comfort wards past the reserve, the stocks'
demand over the beat, the B6 bounds, the one-day steps, the kept tables. Each change is marked [repair].  Updated again
by the second repair after the re-verifier's FAIL: the settle's own makes over the beat, a place emptied within the
beat, the kept tables' prune. Each of those is marked [repair 2].)

WP-05's and WP-17's doc deltas (runs/wp05/doc_delta.md 1b, runs/wp17/doc_delta.md 1b and 2a) are not on `docs/` yet.
Apply them, then the replacements below, which supersede the parts of theirs that the remote tier at 120 s and the
ledger's closed form within a beat made wrong.

## 1. `docs/hollow.md`

### 1a. WP-05's subsection `### The factory's ledger (economy.py, beat2.py) - v2 hives`

Replace its paragraph beginning "`economy.settle` (once a beat, closed form in dtc, at most a game day):" and the
first bullet ("**Power per deck.** ...") with:

```
`economy.settle` (once a beat, at most a game day) settles the beat in closed form within it, whatever its length - a
near beat's second, a far beat's 20 s, a remote beat's 120 s, a day caught up at once - so the tiers change how often
the ledger is settled, never what it decides (plan WP-ECONZ):
* **Power per deck, event by event.** Need = a base (0.05 / 0.08 / 0.10 pu a deck by size) + every powered device's draw
  for whom it holds + its idle draw + the comfort lamps (the comfort kinds - Shelf Ward, Orchard, Somnarium, Consoler,
  Lavage, Hush Cradle, Vigil Lantern - keep whom they hold warm on floor lamps while their deck's heat is under 0.7,
  counted as care). Supply = the power makers x the trunk (0.92 + 0.06 brine); the trunk runs through the engine deck,
  so while deck 3 is dark the lit decks run on the battery alone. The battery (`hive["lumen"]` whole cells +
  `power.lumen_f`, 0.05 pu-gh a cell) covers a deficit, capped at 0.10 + 0.05 a String - care's share uncapped and from
  every cell. Care first. Between two events every rate is constant, so the banks, the cells and each deck's heat move in
  closed form and the next event's clock time is exact; the events are a band crossed, a deck dark or lit again, the
  free cells or every cell run out, a move landing at its ETA (until then she counts in her old place - for the draws,
  the heat target and RELEASE's order alike), a power maker's or a cells' maker's turn (`economy.stepped`:
  its row makes power, or lumen it banks itself; taken inside the beat every 20 clock s while it holds someone, with
  the ledger as it stands then), RELEASE's next device, a dark deck's women moved, a deck's heat crossing 0.7. Each
  release or move happens at its time with its places worked to it (`background.work_to`, `put_at`). Bands: FULL >= 0.6,
  DIM (rates x P / 0.6), SHED (shed <= 2 idle, drawing nothing; the doctrine's own kinds one band higher; [repair] a deck
  that fell under 0.3 lights its shed kinds again only once its bank is back at 0.32 - a hysteresis: SHED itself lifts
  the bank, so a deck whose supply lies between its two needs cycles between 0.3 and 0.32 at a pace of its own instead
  of crossing 0.3 back and forth without end), RELEASE (one
  device every clock second lets its women go - by the kind's own shed, lowest first, the doctrine's own kinds last
  within their band; care kinds and spring-held niches hold), FAILED (< 0.05: the deck's powered holders let go the
  moment it goes dark, and anyone a powered holder takes in there later; kinds that make power never do). A dark deck
  lights again by a black start (a Wright's spark: charge 1.0 -> the bank at 0.2), by the wheel's own walkers (deck 3,
  at the moment its bank climbs to 0.1), or - decks 1 and 2 - one game hour after deck 3 and they stood so, at that
  clock time. `hive["power"]` stays the mean of the banks for v1 readers; `power.dry_t` says when the battery last ran
  dry (while it is).
```

And replace its bullet "**The lumen care reserve** (audit D3): ..." with:

```
* **The lumen care reserve** (audit D3): 6 game hours of every deck's care load, sized as if the halls were cold. Only
  care draws it: the battery's other discharge, lumen eaten by devices and lumen loot stop above it. A dark deck's care
  kinds and its wards' lamps run from the cells, so its women stay warm. A quarter of a game hour after a deck goes dark
  every woman on it (held, penned or set down loose there) is moved to a lit deck - a failing woman to the recovery
  kinds that treat her, anyone else to the kind she was in (a berth to a berth) or a ward, never to a recovery kind she
  does not need - out of the world at that moment, in the world by a Keeper's order. With no ward free a woman loose or
  penned goes to the emptiest pen of a lit deck, past its room if every one is full (a dark hall is cold); a woman held
  in a care device keeps her reserve-fed place until one frees - and the moment the cells run dry she is let out of the
  cold device to a ward or a lit pen (past its room if need be): no woman stays in an unpowered care device. [repair] So
  too a comfort kind that holds without power (the Shelf Ward's springs): past the reserve, once its deck's halls are
  cold (under 0.7) - the cells' dry moment or the heat's crossing, whichever is later - its women are let out to a ward
  or a lit pen; warm halls keep them. A woman in the world set down on a dark deck past the reserve, or loose or penned
  there with no ward free, gets a Keeper's order to the emptiest lit pen (why "dark", priority 3).
```

In its bullet "**Lines.**" replace "Heat: made by labour and fevers, delivered by the Heart's flow, shared by need." with:

```
Heat: made by labour and fevers, delivered by the Heart's flow, shared by need - each deck's heat moves toward that
target within the beat in closed form (the comfort lamps switched at the crossing of 0.7).
```

In its bullet "**Stocks.**" after "(`economy.put`; the vine's gel and the cradle's resin are put by the settle until
their modules do)" add: "for the hours each woman was in the place within the beat", and replace its sentence on the
demand ("what every device would eat in the beat at full satisfaction") with [repair]: "what every device would eat at
full satisfaction over the hours it worked within the beat - its occupants' hours there (a woman who came in late counts
from her arrival, one let go early until then) and, for a powered kind, only while its deck let it work (dark, or SHED
for a shed <= 2 kind: idle); the gel and drinking water of the held and the loose likewise. The other instantaneous
lines (torque, rhythm, flow, nerve, calm) read their targets as the beat ends and move toward them from its start - a
transient within their 20-60 s time constants".  [repair 2] And in its bullet "**Lines.**" after "the stored ones (sap,
pneuma, charge, brine) integrated" add: "- what each maker adds to them, to the cisterns and to the stocks no v1 code
makes yet (the vine's gel, the cradle's resin) over the hours each woman worked it within the beat and what its deck's
power let it do at each moment: the bank / 0.6 under FULL, idle in SHED for a shed <= 2 kind and on a dark deck, a care
kind by its deck's care fed; a place emptied within the beat by its women's own units for their hours there; the
satisfaction and multiplier a make reads are the last settle's (lines before stocks, 2.4.1)".

In its last paragraph replace "`economy.needs(H, hive)` (the Cantor's need vector, 0..1)" with "`economy.needs(H, hive)`
(the Cantor's need vector, 0..1; goods on the belts, in the gullets and the capsules count as on their way, 0.8 x)", and
replace the message "`{t: 'hollow', kind: 'levels', hive, pw, band, tq, sap, water, pneuma, haem, gel, serum, resin}` in
steps of 0.05" with "`{t: 'hollow', kind: 'levels', hive, pw, band, tq, sap, water, pneuma, haem, gel, serum, resin,
belt}` in steps of 0.05 (`belt`: the belts' speed in blocks a second, logistics.belt_speed - 0 under torque 0.3)".

Add at the end of the subsection:

```
The economy's per-beat scope (`with economy.scope(hive):` - beat2 holds it over the whole beat) reads the hive's device
table without walking every device: the table (each device's row and deck, the devices that bank a stock, make each
resource, draw on each deck, eat a stock, need heat, name a multiplier, take their turns in the window) is kept from beat
to beat and checked so it never goes stale - at a scope's first read every device must still be the record it was built
from, of its kind and on its deck, and every one of its kinds' registry rows the same; at every later read the device
set; occupancy, broken flags and state are read live; `economy.invalidate(hive)` (beat2 after growth) makes the next
read check it whole. A kind's work passes its own occupancy to `economy.made` (`background.occ_of`), or `made` reads
the device's own. [repair] Outside a scope every read checks the kept table whole (one pass over the device set); a
dropped hive's table is let go with it, and `economy.forget()` lets every kept table go (a world unloaded). [repair 2]
A hive held once - as the manager holds each - keeps its table while another hive's is built (the count of a hive only
the cache holds is measured, not assumed); a hive beat2 has beaten is held by background's I/O queue and budget until
the world's unload clears them with `economy.forget()`. A kind's own make in its `work()` (`economy.made` over a span)
reads its deck's power as it stands when it is worked: within a long beat the cursor works it after the ledger, at the
beat's end.
```

### 1b. WP-17's subsection `### The background (background.py) - v2 hives`

Replace its first paragraph with:

```
A far or remote hive runs the same rules as a near one, in closed form, so the hive the player comes back to has
lived its days (its stocks, its machines, the women's bodies, their moves) and the tiers change how often and how much
at once, never what happens - at ECONOMY 9.1's cadences (tests/test_hollow_background.py: EQ along a game day and
B-EQ over 3 game days at 1, 20 and 120 s beats; D6 past the care reserve at 20 s, 120 s and one-day steps). [repair] A
game day caught up in one step keeps every clock rule at its time and the care rules, but its power timeline is
approximate (its power makers' turns at most 12 in the step, the other devices in at most 3 steps, satisfaction and
multipliers read once). Before its ledger the beat lands its due moves at their ETAs (`background.ready`); the ledger's window takes
the power makers' and the cells' makers' turns at their times (`background.turn_steps`), so the cursor passes over them.
```

In its bullet "**Tiers**" replace "A beat every ~1 real s near and 20 clock s far and remote (`EVERY`; ECONOMY 9.1's 120 s
remote beat is `EVERY_DESIGN` and returns once the ledger's per-beat rules are step-size independent; `due(H, hive,
now, last)` for the manager's loop); the Cantor then decides every 30 / 40 / 40 clock s." with:

```
A beat every ~1 real s near, 20 clock s far and 120 clock s remote (`EVERY`, ECONOMY 9.1's table; `due(H, hive, now,
last)` for the manager's loop); the Cantor then decides every 30 / 40 / 120 clock s.
```

In its bullet "**The cursor**" replace "The economy's settle-scoped cache is held over the turn, so a kind's `ECO.put`
does not walk every device for the caps;" with:

```
In a beat whose ledger took the stepped devices' turns the cursor passes over a power maker or a maker of cells
(unless it is overdue). The economy's per-beat scope is held over the turn, so a kind's `ECO.put` does not walk every
device for the caps;
```

## 2. `docs/testing.md`

### 2a. WP-17's row for `tests/test_hollow_background.py`

Replace "the near beat of a 267-device stand-in hive <= 3 ms mean, <= 8 ms max (the far beat <= 12 ms max). Expected
failures (XFAIL, printed with their numbers and owners, never failing the suite): ECONOMY 9.1's 120 s remote beat along
the day, over 3 days and past the care reserve, one-day steps past the reserve (WP-05/closer); the whole beat's record
I/O beyond the background's share (WP-21, WP-22)" with:

```
the near beat of a 267-device stand-in hive <= 3 ms mean, <= 8 ms max, the far beat <= 8 ms mean and <= 12 ms max
(9.6's own max; the mean at twice its 4 ms, which is reported) [repair], the remote (120 s) beat <= 16 ms mean, <= 24 ms max and less CPU a game
hour than the far beat (each with the ledger's share). EQ, B-EQ and D6 hold at ECONOMY 9.1's 120 s remote beat and in one-day steps (the staffing measured
from the worked spans: Staffing). Expected failure (XFAIL, printed with its numbers and owners, never failing the
suite): the whole beat's record I/O beyond the background's share (WP-21, WP-22; the ledger window's power releases and
dark decks' moves are care and safety events at their clock times, outside the per-beat cap)
```

and its time "~16 s" with "~15 s".

### 2b. A new row (anchor: after the row for `tests/test_hollow_background.py`)

```
| `python tests/test_hollow_econz.py` | ~2 s | the economy closer of phase I-C: the per-beat scope and the kept device table never stale (a device grown and broken within a scope, a record replaced, a deck changed, a registry row replaced or the rows cleared, invalidate(), occupancy live, the table kept while nothing changed); the ledger's clock rules within a beat at every beat size (decks 1 and 2 lit through the trunk at the same clock time in beats of 1, 20, 120 s and a game day; a deck dark mid-beat and its women moved DARK_GRACE_H later; the battery dry and the care kinds' women let out at the same moment in 20 s, 120 s and one-day beats, and so inside a dark deck's grace; the heat line the same at every beat size when a woman lands in or leaves a heat maker mid-beat and after a dark deck's moves); past the care reserve with every lit pen full the women to a lit pen all the same; [repair] a dropped hive's kept table let go; SHED's way back up at 0.32 (a deck at the SHED/DIM boundary cycles at the same clock times at every beat size, a bounded number of events); a spring-held comfort ward's women let out when its halls cool past 0.7 after the reserve (at every beat size, inside a dark deck's grace too; kept while warm; in the world a Keeper's order to a lit pen); the stocks' demand and the gel over the hours each woman worked (a landing mid-beat, a release, a deck falling into SHED); [repair 2] two hives held once each keep their kept tables; what a maker adds to a stored line, the cisterns or a stock over the hours each woman worked it and its deck's power at each moment (a landing, a departure by her own units, a deck falling into SHED, a falling DIM bank, a cradle by its care fed - the same at 1, 20 and 120 s); a care kind's woman in the world ordered to a lit pen at the dry time, a Cocoon keeping its woman beside a ward letting go, every pen full and the woman in the world still ordered to a lit pen; the levels message's belts and the goods in transit in the need vector |
```

### 2c. WP-05's row for `tests/test_hollow_economy.py`

Add after its E2 description: "RELEASE one device every clock second at any beat size (beats of 0.5 s and one window of
2.5 s let the same three go)"; to its P-2 description: "and the belts' speed"; and to its D3 description [repair]: "the
reserve spent, the spring-held ward's women let out to a lit pen with the care kinds' (its halls cold)".

## 3. Notes for the closer (not docs)

* `background.EVERY["remote"]` is 120 now (`EVERY == EVERY_DESIGN`): WP-17's deviation 12 is retired.
* The ledger's held-hours stat the WIP had added is gone (`eco["stats"]["held"]` is not written).
* economy's `TURNS_MAX`-style constants: `background.TURNS_MAX = 12` (a stepped device's turns in one beat at most),
  `economy.RELEASE_EVERY = 1.0` clock s, [repair] `economy.DIM_BACK = 0.32` (SHED's way back up).
* [repair] `economy.forget()` is for the manager's world unload (WP-30); the kept tables of dropped hives also go by
  themselves when the next table is built.
* [repair 2] A world's unload should clear background's per-hive tables too (`_IOQ`, `_BUD`, `_ORD`, `LAST`: WP-17's)
  - each holds the hive records beat2 has beaten, so a dropped world's hives stay in memory until then (WP-30 calls
  both). `economy.made(H, hive, dev, res, h)` from a kind's `work()` reads the power factor as the ledger stands when
  the device is worked; a span inside a long beat worked by the cursor after the ledger reads the beat's end - a `t`
  argument reading the ledger window's power timeline (`_Window.ptl`) is the way when WP-21's kinds put through it.
