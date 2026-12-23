# WP-23 doc delta (plan 4.6) - for the I-D closer; nothing here is applied by the builder

Branch `fp/wp23`. Targets: `docs/hollow.md` and `docs/testing.md`. Apply after WP-22's delta (its Cantor v2 subsection is
named here), WP-15's (logistics), WP-16's (growth) and WP-26's (the snapshot fields `tend` and `called`: this package feeds
them, WP-30 sends them).

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, after the row for `logistics.py`): a new row

```
| `chores.py` | the work of a factory hive: the chore index (which machine wants what done), the one hand that does a chore (`do`), the hive's unseen hand, the crews of the decks (`crews_v2`), what a unit's hands are at (the snapshot's `tend`), the Throatway's promises and the vital floor's calls for a Keeper |
```

### 1b. The factory below, "Keepers' orders" (anchor: the bullet `* **Keepers' orders**: one Keeper to a captive`)

Old text, from `In a v2 hive a free Keeper takes the vital floor's orders` to `are castes v2's (ECONOMY 6.4).`; new text:

```
  In a factory hive the vital floor's orders (`failing`: to recovery) come before every other thing a Keeper does, on
  whatever deck (`chores.floor_watch`); among the rest he takes them by their weight (`prio`), then by the way - 30 m a
  deck, and a metre off his own decks counts three, which he leaves only for prio 2 and up - and a metre nearer for every
  second an order has waited since it was first posted (`t0`), at most 600 s' worth: none waits for good; a recovery's a
  little sooner, a gallery order behind the hive's work (`alien_mind.ORDER_*`; v1 hives keep nearest first). The crews of
  the decks, the capsules and the bells are below ("The castes of a factory hive").
```

### 1c. A new subsection (anchor: under `## Server internals`, after `### The castes' minds (alien_mind.py, alien_actions.py, alien_lines.py)`)

```
### The castes of a factory hive (chores.py, alien_mind.py, alien_actions.py)

A hive of generator 2 works from its chore index; what the castes' minds do in a hive of generator 1 (above) is unchanged,
and holds here too where nothing below says otherwise. No unit looks through the hive's machines for its work.

The chore index. A chore is a row of its kind (kindspec `chores`: job, castes, the rule it is open under, weight, seconds,
materials, effect, unseen hours, claim): open while its rule is true of the machine - a rule on whoever is in it, of any of
them - and shut when it is not, whoever did it and however it came about. `H.devices.chores` is `{job: {device id}}`, never
saved; `chores.beat` (in every hive beat, through `alien_mind.bg_hive`) looks again at each machine whose state was touched
since, at the others in turn (all within 10 clock s with the player near, all at every beat when she is not), and whoever
reads the index has the last touches looked at first (`on_touch`, `Devices.dirty`). Saved on the machine: `ch` (the jobs open
now), `ch_t` (when each opened), `svc_t` (its last service; a new machine's first comes due one to two days after it was
made, each at its own time). Every kind has `repair` (a fault: silk and a plate; the hive's lamps and wheels a gem too),
`regrow` (broken: bloom and silk) and - with a dial or anything to sabotage - `service` (two days since the last, a dial off
its setting, or something done to it). Six more no machine hosts (`HIVE_JOBS`): a growth opened at its alcove, a design worked
in, a wall put back, a spark to a dark deck, a crate up the stairs, the hoard sorted.

Doing one: `chores.do(H, hive, dev, job, by, now, out, **kw)` is the only way, for a unit's hands as for the hive's own hand:
`by` is a unit of the hive or `"hive"` - the player, a stranger, a captive and nobody are refused (`refusal`: "gen", "hand", "no
such chore", "closed", "materials") - the rule must be true at that moment, the materials all there or nothing is done, and
they are spent only when the effect says the work was done. The effect is the kind's own method of the row's `fn`, or one of
the framework's (restart, unjam, collect, service - every dial back, whatever was done to it found -, repair, regrow, ...).
What it yields the hands carry off (`out["goods"]`), or it goes to the deck's gullet. Out of the player's sight (80 m, or
another deck) the hive's own hand does a chore `unseen_h` game hours after it opened, while one of the caste lives in the
hive and nobody is at it; repairs, regrowth and walls are growth.py's there, and trays the goods post's.

A unit's choice (`chores.offer`): the best two open chores of its deck, each its weight x (0.6 + 0.6 tend), less the way
(d / 200, at most 0.3; a deck counts 30 m), as candidates of the brain beside everything else it might do. Off its own decks
the way counts three times, and only a chore of weight 1.2 or more (a repair, a machine at a standstill, a dark deck) calls it
there; a deck whose last Wright, Drone or Keeper is gone is worked by the nearest one's. `HollowTend` fetches what the chore
takes from the nearest gullet (or a bowl from a vine), stands at the machine's stand, works for the chore's seconds with its
hands where the row says, does it - or finds it done, and leaves it alone 45 s. While the work lasts the snapshot carries
`tend: {k, j, at}` with anim `work` (docs/client.md, "At work").

The crews (`crews_v2`: 24, 35, 46 in a small, medium, large hive): the Masks, Pilots, Seekers and Reapers on the surface as
in v1, the Cantor by its dais, and a crew to a deck below it - Keepers by how many a deck holds, Wrights by its machines (one
of each at least), Drones by its gullet and the Vault Hall, Sentinels at the gate, on the Long Throats and by the seal-doors.
Each has a home (`hollow.home`, the index's `hhome`) and a deck (`hollow.deck`, `hdeck`): a rest niche of its deck, a post for a
Sentinel. A hive founded before this knows no decks: they are read off the homes.

Keepers. First a body the vital floor let out or is about to (`failing`, prio 3): `chores.floor_watch` names, at every beat,
the nearest Keeper who leads nobody, whatever his deck; after 5 clock s with none, one who leads someone on a lesser errand,
who lets go of that cord (she stands loose, her order anyone's again); one who has not come to it in 12 s is passed over. He
goes at once and across the decks; an order 10 clock s old rides the Throatway where it stands. A woman the floor let out
(`tended`) is never stung, lashed, crowned or hunted: she is fetched, by the cord or slung. Then, by weight: a captive freed or
loose; a capsule he is promised to; the Cantor's orders; the bells; the hungry; a crown that slipped; the chores of a Keeper's
hand; a round among the stock of his decks. When the hive thinks again while he is on the way with her, he turns for the
place the new order names.

The Throatway (kinds whose session is a `transit`; until one is live everybody walks): to another deck a Keeper leads her to his
deck's station and reserves the free Keeper of the far deck nearest the other one (`reserve_keeper`: `order["far"]`, renewed
while it is wanted, gone after 90 clock s) - no capsule leaves with a captive nobody is promised for - then puts her in and
sends it (`order["via"]`, `["ride"]`, `["legs"]`). With nobody free over there he waits with her 20 clock s, then takes the stairs; the
floor's orders do not wait. The other goes to his station meanwhile (`HollowHandoff`): his hand at the hatch until it has
docked, 1.6 s letting the air of the hall in (the station's `meet`), then he takes her out and goes on with her order. A capsule
that has not left within a game hour gives her back to whoever is nearest; docked and shut with nobody at it, it opens by itself
after 60 clock s (the Throatway's own rule). The way in (the Maw), the way out and the gallery are walked.

The bells (the Calling Carillon). A hushed woman who knows a call may be moved by it: a Keeper plays the pattern of the place
some of the orders name (`HollowCall`, 4 s at the bells), and up to six of the women held on that deck answer or do not:
`call_answer` = 1.2 calls (hush - 0.2) - 0.4 will - 0.3 fear, nothing at all under a hush of 0.35 or for a pattern she hardly
knows (0.3); over 0.3 she gets up and walks there by herself (`HollowCalled`: slow, dazed, by ways with no shut door in them;
the snapshot's `called`), and the machine takes her as if a Keeper had brought her. An alarm stops her where she stands for
30 s; bells that fall silent, or a scrambled drum, let her go: she comes to herself in a corridor of theirs, with nobody's hand
on her. One who does not go hums over it, and the tune loosens the call's hold on her and on the women beside her (calls -0.05
and -0.02, her hush -0.02): she is led by hand. An order is left to the bells 120 clock s at most.

What a Keeper sees (ECONOMY 6.5). A held woman in terror for 20 s (an urgent mode of her kind's) brings an order for the
nearest free Consoler, and back to her machine when she is calm; with none free, a breath of the Censer of her hall. A Wright
looks over a machine whose crowned worker has fought it for a minute. A captive freed or loose is taken back to a pen, one who
got away before to a berth, a failing one to the healing halls. A woman whose crown slipped on a scream is settled: a Keeper
stands before her 6 s, and eases the crown (two pulses' tightening, never below its first grip). Nothing here punishes: the
answer to distress is always a move, a breath, a word or a gentler hold.

Drones carry trays, what lies loose and what the others bring to the nearest gullet of the goods post; while the tube has no
breath (`eco["fb"]["walk"]`) they carry the lower gullets' crates up the stairs to the Vault Hall (`HollowGoods`). Sentinels keep v1's
watch on their own deck and go where a Vigil saw something there; when the alarm is at 0.6 or a heart was cut out one of them
stands before the column, and by a seal-door gone slack when the sap runs low. The Cantor reads a finished reckoning at the
Lattice; a Mask whose face holds sits at the Mimic Glass (`dev["mask_seat"]`) while somebody sits before it and the hive means to
send it to a town within two days. When the Inmost Heart is cut out of its hive every one of them stands still for 3 s
(`HollowStill`, `cantor.heart_stop`). A raider sent out on a false sum waits where the number sent it, and goes home with nothing.

Out of the world (`bg_hive`): `chores.beat` and `floor_watch` first; an order for a woman in a machine goes by the legs of the way
(`background.adopt`, `move`), one for a pen or the Maw within the beat's budget (`background.io`), looked at again at that
moment - nothing is carried out for a woman who was let go since.
```

### 1d. The tow tether and the thrall crown (anchor: `### The tow tether and the thrall crown (holds.py)`, at the end of its paragraph)

```
In a factory hive the crowns hear its nerves (ECONOMY 2.2): the grip is x (0.7 + 0.3 of the nerve line of the deck she stands
on), and comes back with the line. A scream through a deck's nerves (`ambient`: a woman broken or breaking somewhere below) is heard by
every crowned woman of that deck once: +0.3 on her next breakthrough within 30 s - at a loom three in ten stop their own hands for
a moment - and the hive notes whose crown slipped (`chores.table(H, hive, "slipped")`: a Keeper comes to settle her).
```

## 2. `docs/testing.md`

### 2a. A new row (anchor: the suites' table, after `python tests/test_hollow_aliens.py`)

```
| `python tests/test_hollow_castes2.py [seed] [--unit] [--only C1,C7,...] [--kind KEY]` | (time) | (text: see the report) |
```
