# WP-15 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder (updated by the repair round and the post-merge fix, Dec 19)

Branch `fp/wp15`.  Two shared docs: `docs/hollow.md` (three edits) and `docs/testing.md` (one row).  WP-05's delta adds
rows after the `logistics.py` row and a subsection "The factory's ledger (economy.py, beat2.py)"; these edits are meant
to be applied after it (their anchors still hold if it is not).

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, the row for `logistics.py`)

Old:

```
| `logistics.py` | conveyor belts, the gullet, vaults |
```

New:

```
| `logistics.py` | conveyor belts, the gullets, the vaults; in a v2 hive logistics v2 - trays, belts by torque, a gullet a deck, goods capsules by pneuma, the Drones' stairs, the Vault Hall mirror and the hoard with its router (economy_minds.md 2.8) |
```

### 1b. The effects table (anchor: `## Effects (`{"t": "fx", "kind": ...}`)`, after the line that names `hollow_gulp`)

Add one sentence at the end of that paragraph:

```
A v2 hive's goods capsules send `hollow_capsule {id: "goods:<hive>:<n>", from, to, dur, cargo: "goods", nid: null}`
(from deck 2's or deck 3's Spine station to the Fold's; `dur` the rest of its 8 or 14 s ride; one capsule in a deck's tube
at a time) to a browser within 128 m.
```

### 1c. A new subsection (anchor: under `## Server internals`, after `### The factory's ledger (economy.py, beat2.py) - v2
hives` - or, without WP-05's delta, after `### The Cantor and missions (cantor.py)`)

```
### Logistics v2 (logistics.py) - v2 hives

A v1 hive's belts, gullet and vaults are as they always were (a gen-2 hive whose ledger is not set up yet keeps them
too, its belt lines swept where they lie, its watch radius its reach + 30).  A v2 hive (`economy.is_v2`) moves its goods
for real, and nothing is credited before it arrives:

* **Two kinds of goods.** The hive's products are counts in the ledger's stocks.  The things taken from people are
  items in the **hoard** (`hive["vault_q"]`): each keeps its identity (`owner`, `from`), oldest first, at most 400
  stacks (past that the oldest are lost).  `store()` (strips, hauls, a v1 kind's delivery) puts into the hoard; the
  router banks the hive's own products among them as it sorts.  Goods in a tray, on a belt, at a gullet or in a capsule are in transit:
  `logistics.pipeline(hive)` counts them for the Cantor; nobody can draw them.
* **Trays.** `logistics.put(hive, res, n, dev)` puts a product into the device's tray (`dev["tray"]`, at most the kind's
  `tray` - TRAY_MAX by resource; a full tray spills the rest, counted) and anything else into the bank
  (`economy.put`).  Haem, ichor and gel go by vein straight into their banks.  While torque >= 0.3 the belts carry
  every tray's whole units to its deck's gullet within the beat (riding the belt as items when the player watches and
  a belt runs beside the device); under 0.3 the belts stand and the trays wait for a Drone (`collect`), or empty
  themselves out of sight after 2 game hours (a loom's 3).
* **Belts** run at (0.4 + 1.0 x torque) x (0.9 + 0.1 x rhythm) blocks a second and stand under torque 0.3.
* **Gullets**, one a deck.  Deck 1's is in the Vault Hall: what reaches it is home.  Decks 2 and 3 send their goods up
  the Spine in goods capsules while pneuma >= 0.3: one capsule in a deck's tube at a time, the next leaving when the
  last is up (8 or 14 clock s a ride), each with up to 4 crates of 6 units, 0.004 pneuma a crate once a Lung is built
  (before that pneuma holds its founding value).  Under 0.3
  the crates wait and the Drones carry them by the stairs, a crate a trip (`haul` at the gullet, `arrive` at the Vault
  Hall); out of sight a Drone's round trip takes 2 game hours from deck 2, 3 from deck 3.  A frame's gem lands on the
  belt beside it when the player watches; out of sight the belt carries it to the gullet (or it waits on a standing
  belt).  The hive's own items left on a belt nobody watches are delivered.
* **The Vault Hall mirror.** Every 5 real s while the player is within 96 m of the vaults (and at once when a hoard item
  leaves by another hand), every vault chest is read against what was last written there (`tile["mir"]`), then the
  chests still as last written are written with their share of `VAULT_LAYOUT`: chest 0 the gems (by the mix the frames
  made) and geodes (large stones, `geode: 1`), 1 the plates, silk and the lumen cells above the care reserve, 2 the
  vials and flasks, 3 salt, resin, slates and bobbins, 4.. the hoard oldest first.  A stock with a reserve shows only
  what lies above it and nothing while a care debt stands (lumen: the care reserve, audit D3).  No chest offers more
  than a non-care hand may take: the mirror runs at once when what may be taken of a stock falls under what its chest
  offers (the stock fell, a care debt on it stands, its reserve rose - more women in care; the reserves are worked out
  every tick while the player holds one of the hive's vaults open, and at the first tick of one just opened), when the
  hoard changes or when the chest the player holds open was changed, and a chest offering more of something than its
  share is written over - the open one too, its window sent again to the connection that holds it (otherwise the open
  chest is not written).  A chest that changed was looted or given to: what is missing is debited from the stock it
  showed - at once only what a non-care hand may take, the reserves being care's alone; what a take outran (a draw
  landing between the chest's write and the take's booking) is owed (`eco["logi"]["owed"]`, counted in
  `eco["stats"]["looted_short"]`) and paid out of the stock's free goods as they come (`eco["stats"]["looted_paid"]`)
  before that stock is offered again, so nothing is made from nothing - or from the hoard by identity, counted in
  `eco["stats"]["looted"]`, tagged to the player (the attribution tags), and the hive finds it -
  `alarm.raise_alarm(H, hive, "loot", 0.03, by=player, pos=chest)`, at most once in 30 real s, nothing in creative
  mode; what the player put in becomes the hive's (food into the gut's queue, its products into their stocks, the rest
  into the hoard).  A vault broken open spilled what it showed: that is taken too.  A chest record that is not one the
  mirror writes (a junk save) is taken as what the chest holds - nothing booked - and put right.  Far from the Vault
  Hall nothing is read or written (one last reading as the player leaves).  `Logistics.after_beat(hive)`, called right
  after a hive's beat, pays what is owed and writes a stale chest over at once, so the beat's draws never race a take.
* **The hoard's router** (`hoard_route`): food to `S["food"]`, tools to `S["tools"]`, medicine (bandages, splints,
  potions that heal and do not poison) to `S["medicine"]`, coins to the purse, the hive's own products (plates, silk,
  cells, stones) to their stocks; valuables - a stone taken from a person (it carries an owner or a "from") among them -
  stay as the Masks' lure bait (`take(hive, "bait", 1, why, out)`), everything else stays, sorted.  Each routed thing is
  remembered by identity (`eco["stats"]["routed"]`, the last 64).  A working Lexicon Well routes 10 a game hour; without
  one the Drones sort 3 a game hour out of sight.
* **The vault-read API**: `stock_items(hive, key)`, `take(hive, key, n, why, out=None)` (stocks above their reserve and
  never in a care debt; the commonest stones first; hoard things by identity), `put`, `hoard_add`, `hoard_route`,
  `collect`, `gullet_put`, `haul`, `arrive`, `pipeline`, `belt_speed`, `made_here`, `chest_rows`;
  `Logistics.beat(hive, now)` and
  `.mirror(hive)` / `.reconcile(hive)` (run by `Logistics.step` - a beat every clock second while watched, every 10 out
  of sight; the mirror on its own 5-second pass); `.after_beat(hive)` right after a hive's beat.  The state is
  `hive["eco"]["logi"]` (saved with the hive; `owed` among it).
```

## 2. `docs/testing.md`

### 2a. The suite table (anchor: `## The suite`, after the row for `tests/test_hollow_economy.py` - or, without WP-05's
delta, after the row for `tests/test_hollow_route.py`)

New row:

```
| `python tests/test_hollow_logistics.py` | ~1 s | logistics v2 on stand-ins (economy_minds.md 2.8, 11 E8): a v1 hive's store, flush, drop_on_line, belts at 1.1 b/s and gullet unchanged, a gen-2 hive without its ledger on WP-02's geometry; trays up to TRAY_MAX (the spill counted, fluids by vein), the belts carrying whole units within the beat, standing under torque 0.3 (TRAY_H out of sight, a loom's 3 gh), collect; belt speed (0.4 + torque) x (0.9 + 0.1 rhythm); a gullet a deck, deck 1's home at once; goods capsules by pneuma (one in a deck's tube at a time, up to 4 crates of 6, 0.004 a crate once a Lung is built, home after the ride, the Drones' stairs out of sight only, haul and arrive, one fx a capsule, a long beat's catch-up at most 200 crates); a frame's gem's whole journey to the Vault Hall's chest at the line shaft's speed; the Vault Hall mirror (written only as last written, a taken stack debited, counted, tagged and raised once in 30 real s - none in creative mode -, gifts, the care reserve's gate, a care debt, the open chest, a broken vault, old contents migrating, stale chests refreshed at once, taken stones leaving the mix); no chest offering more than a non-care hand may take (the D3 race - a take never under the care reserve -, the open chest written over with its window sent to the joined tabs or the opener alone, a fallen stock written at the next tick, a care reserve that rises with the chest held open or opened later, a gift shown once, a take and a shut chest within a tick); what a take outran owed and paid (the race in the game's tick order, the same with after_beat, a scripted client racing every pass, lumen owed paid only above the care reserve); store into the hoard and the hoard (identity, FIFO, 400) with its router (a person's stone is bait, an owner or a "from"); the vault-read API; the pipeline; the sweep-up; the one-pass gather of a gen-2 hive's line items; a watched long beat's fx; junk saves and junk vault records |
```
