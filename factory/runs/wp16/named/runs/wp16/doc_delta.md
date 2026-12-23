# WP-16 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

Branch `fp/wp16`. These deltas build on WP-05's (`runs/wp05/doc_delta.md`) and WP-17's (`runs/wp17/doc_delta.md`):
apply those first - WP-17's Files row names `growth.py` among the stubs and its subsection "The background
(background.py) - v2 hives" is the anchor of 1b.

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, WP-17's row for the stubs)

Old (WP-17's row):

```
| `growth.py`, `ambient.py`, `social.py` | repair and growth, the ambient record, social life - stubs the beat already calls (filled by later packages) |
```

New (two rows):

```
| `growth.py` | a v2 hive's repair, growth and decline (economy_minds.md 3): wear, faults, repairs with clot-silk, breaks, regrowth with bloom, growth into the plan's growth slots (the queue, the bud steps, the device at the end), upgrades with designs, broken walls mended, decline and dormancy |
| `ambient.py`, `social.py` | the ambient record, social life - stubs the beat already calls (filled by later packages) |
```

### 1b. A new subsection (anchor: under `## Server internals`, after WP-17's `### The background (background.py) - v2 hives`)

```
### Repair, growth and decline (growth.py) - v2 hives

The beat (beat2.run) calls growth.step once a beat. A v1 hive is never touched: its broken devices stay broken.

**Wear.** Every device wears (0.3 + 0.7 x how busy it is) x (1 + 0.5 x (1 - rhythm)) / (12 x 24) a game hour - a
busy device reaches a fault in 10-12 game days, an idle one in 33-40 (by the rhythm); twice as fast on a deck that has stood dark for a
game day. A beat looks at a round-robin slice of the devices (every device at least every 20 clock seconds, all of them
in a far beat or a one-day step) and at every device bearing an event (faulted, broken, regrowing, a flaw waiting),
each over its own time since it was last looked at, and works out the moments in between - a fault, a repair, a
break, a regrowth - in time order across the hive, so a one-day background step and a day of one-second beats give
the same hive, and when the clot-silk runs short it goes to the repair that came due first.

**Faults and repairs.** At wear 1 (or when a flawed design's fault comes due) a device faults: its output is halved
(economy.mult's fault factor), its tile shows `st.fault`, and a Wright's repair chore opens. Out of the player's sight
(more than 80 m away, or on another deck than hers) and with a Wright in the hive, the hive repairs it itself 1 game
hour after it faulted, taking a clot-silk and a chitin plate (a gem more for the glass and coil kinds, a neural silk
more for the neural kinds) all at once - or waits while they are short. Near the player the repair is a Wright's in
the world (the chore index; until it lands the fault waits).

**Breaks and regrowth.** A fault left two game days breaks the device: it switches off, its tile shows `st.broken`,
and every woman in it is let go and placed at once - out of the world into a free place of her own kind elsewhere, a
store, recovery if she is failing, else a pen; in the world with a Keeper's order (priority 3). A broken device (also
one whose anchor block was broken) is regrown: 2 game hours after it broke, out of sight, the hive packs it with a bloom
flask and two clot-silk and it regrows over half a game day (`st.gr` 0 -> 1 on its tile); then it is new - on, unworn,
its upgrades and any flaw gone - and its anchor block is put back where it is missing (a Wright's tracked edit, or
queued for its chunk), never onto anyone standing there.

**Growth into the growth slots.** Once a game day the hive looks at its persistent bottleneck - the needs it has felt
over the last three game days, by what each kind makes, half again for the kinds its doctrine wants - and queues a
growth: a live kind only, into a free growth slot that takes it, at most two of a kind (grown and queued counted
together) and 4 / 6 / 8 grown in all (small / medium / large), two queued at once. With a design from the Mind's-Eye Lathe any such kind; without one only a
kind the hive has built already, at half again the plates and silk. A growth costs 3 bloom flasks, 6 chitin plates, 2
neural silk, a gem or a geode and a design (9 plates and 3 silk without), all paid at once (a growth that waited for
its materials is paid at the end of the beat they came in, never before); the hive never plans one it cannot hold the
materials of (without a Root Bloom its bloom store is under three). Then a Wright starts it at the slot
(out of sight the hive's own Wright 4 game hours after it was paid) and it grows for a game day while the hive has a
Wright: over the slot a chitin burl - a crystalline husk - thickens, the browsers told on every 0.05 step
(`{t: 'hollow', kind: 'bud', hive, id, gr}`), and when the work is done the husk cracks open on the new device (its
record, its blocks and tile, `hive["grown"]`, the `hollow_grow` effect) - once nobody stands where its parts go.

**Upgrades.** When the bottleneck's kind cannot grow and a design waits, the busiest device of that kind is upgraded
(a design and a plate): `dev["up"]` + 1, at most twice. A design a designer spoiled carries her flaw: the device built
or upgraded from it faults 2-5 game days later, and the hive's notes on her count it.

**Walls.** A block of a v2 hive broken (not a device's anchor, not the hive's own edit; both halves of a seal-door)
is remembered (64 at most) and mended out of sight 2 game hours later with a chitin plate, as a Wright's tracked edit,
never onto a person.

**Decline and dormancy.** Decline is the sum of real shortfalls: faults left unmended halve and then break machines,
dark decks wear them twice as fast, and growth reads flags the other modules act on - `hungry` (captives under a tenth
of the hive's places for 3 game days: the takings speed up), `stumble` (a Heart left empty a game day), `leaderless`
(no Cantor and no Keeper to succeed it). A hive that has had no captives and nothing at work for 3 game days falls
silent at once: `hive["dead"]` is set, its devices are switched off, its beat skipped and its map marker greyed. A hive
whose crew is gone (an hour after its last unit died) fails first if it still holds women: its machines go still and
let go of everyone they held (a device, a gallery stand, a tow cord, a crown, a pen) - its Keepers' orders dropped and
anyone put back in its holds let go again at the next beat (the old beat's Cantor and background still run for a hive
that is not dead) -, its seal-doors - the gate's, the
pens' and the halls' - sag and fall from their frames wherever their chunks are in the world (a chunk loaded later
loses them at the next beat), and each woman leaves it on her own feet: in the world the captive mind takes her to the
gate (the router walks her up from any deck through the fallen doors; one standing in a pen whose door fell runs for
the gate) and she is free the moment she is out of its walls - nobody is left to bring her back; out of the world her
walk takes its legs' time and she is free before the gate, set down where a body can stand. "<name> got away from <hive>." is logged once for each, when she does; a failing hive raises no alarm. Only
when the last of its women has gone does it fall silent. (A unit of it alive again while it fails - an admin's - makes
it stir: the machines its fall stopped run again - one that was off before stays off, one broken meanwhile waits for
its regrowth - and the doors it let fall become walls its Wrights mend.) A hive record that never had a crew (a stand-in) never
falls silent.
```

## 2. `docs/testing.md`

### 2a. The suite table (anchor: `## The suite`, after WP-17's row for `tests/test_hollow_background.py`)

New row:

```
| `python tests/test_hollow_growth.py [--unit or --world]` | ~2 s + ~100 s | repair, growth and decline of a v2 hive. Stand-ins (`--unit`, < 5 s): wear at its rate and x2 on a dark deck, the round-robin slices (every device within 20 clock s), the closed form (one beat of a game day = 24 x 50 s = 1200 sliced 1 s beats: every fault, repair, break and regrowth at the same moment, the same materials spent, clot-silk running short); faults (economy.mult x0.5, st.fault); unseen repairs (never in the player's sight, never without a Wright, waiting for materials, a gem or neural silk more by kind); breaks (the women placed at once - their kind, recovery, a pen, a Keeper's order in the world); regrowth (bloom 1 + clot-silk 2, st.gr, new, the anchor back); the daily plan (live kinds only, the cap, two a kind, two queued, the costs, the bloom cap); the growth queue (paid at once, the grow chore, a day of work, the bud steps, the effect, nobody walled in, its closed form); upgrades and a spoiled design's flaw; walls; decline and dormancy (the crew gone: the hive fails - every woman let go of what held her, a device, a pen, a gallery stand, a crown; its Keepers' orders dropped, one put back in a device out of the world let go again; out of the world each walks out and is free before the gate, in the world free out of its walls; silent only after the last; no alarm, "got away" told once each; its crew back: it stirs, the machines its fall stopped running again and no others; idle 3 days: silent at once); one clot-silk for two repairs due seconds apart goes to the one due first whatever the beats; the per-kind cap counts queued growths; a late payment at its beat's end; junk records and v1 hives. World (`--world`, one medium harvest hive): a growth in a loaded chunk and in a saved one not loaded, the bud steps to a browser, a regrowth of an anchor the player broke, a wall mended, a device breaking under a woman in the world, and its crew dying with 21 women in it, by day - every seal-door in the world falls, a woman from a pen, one from deck 3 and one from a gallery stand (and every other woman) walk out on their own feet and are free within 420 clock s, nobody dies, none is left standing in an open pen, where a woman walked out of the world is set down is standable ground out of its walls, then it falls silent |
```

## 3. Notes for the closer (not docs)

* `docs/hollow.md`'s Persistence section may add: a v2 hive saves `eco["growth"]` (`queue`, `up`, `walls`, `flaws`,
  `need`, `can`, `plan`, `ev`, the clocks) and `eco["decline"]` (with a failing hive's `failing`, `out`, `fell`); a
  device saves `wear`, `fault`/`fault_t`, `broken`/`broken_t`, `regrow`, `up`, `flaw`, `ch_t`, `gt`.
* Wiring that is not WP-16's (files of other packages):
  - **WP-30 (manager.py)**: `HollowManager.on_block_broken` should hand a v2 hive's broken non-device blocks to
    `growth.on_block_broken(self, x, y, z, bid, meta, tile, cause, hive=hive)` (G-19's walls); beat2.run is never
    called on a dead hive (the manager's loop already skips them).
  - **WP-23 (chores.py, alien_mind, alien_actions)**: `growth.CHORES` holds the ChoreSpecs of repair, regrow, grow,
    wall and apply (their effects `growth.repair`, `regrow_start`, `grow_start`, `wall`, `upgrade`; their materials
    `growth.needs_of(job, dev)`, taken by chores.do first). growth.step does the unseen path of these jobs itself
    (ECONOMY 3.1-3.2: "unseen: any Wright of the hive"); the chore index must leave their unseen fallback to growth.
  - **WP-22 (cantor v2)**: the decline flags `eco["decline"]["hungry"/"stumble"/"leaderless"]` are for its takings,
    decisions and orders; growth makes its daily plan itself (`growth.plan`) - the Cantor may call it instead.
  - **WP-25 / WP-26 (client)**: the `hollow_grow` effect carries the grown kind as `k` (the message's own `kind` is
    the effect's), the device id as `dev` and `regrow` (true for a regrowth); a bud is drawn as a chitin burl or a
    crystalline husk that thickens with `gr` and cracks open - never a caul or a membrane (audit A5).
  - **econz / closer (economy.py)**: economy.mult applies the fault's x0.5 inside the 0.6..1.4 clamp, so a fault
    takes a device to 60 % at most (ECONOMY 3.1 says it halves the output); the upgrade factor applies only where a
    kind's row names `upgrade` in its mult (none of the 14 v1 rows does), so a v1 device's upgrade changes no output
    yet; `economy.ensure` still writes `eco["growth"]["grown"]`, which N-17 retired (growth reads `hive["grown"]`).
  - **D4 (the Root Bloom)**: its `stores` of bloom (3) is what lets a hive hold a growth's 3 bloom flasks.
  - **D6 (the Mind's-Eye Lathe)**: a designer's `flaw` will flag appends `{"by": nid, "t": now}` to
    `eco["growth"]["flaws"]`; the next design spent carries it.
  - **WP-24 (captive_mind.py)**, found while repairing WP-16's dormancy (the failing hive works without these; they
    would make the minds read an open hive rightly): `_candidates` treats a woman standing in a pen's cells as penned
    (`pen_at` by position) and offers no way out of a pen even when its seal-door is gone - in the world test three
    women stood grieving in an open deck-1 pen for the whole 300 s, so growth now starts such a woman for the gate
    itself (`_from_pen`: the captive mind's own HollowEscape, at most every 30 s); the mind should read the fallen
    door (a pen without its door is no pen) and growth's nudge could then go; `HollowEscape._door` and
    `_sealed` count any seal-door block standing at the gate, unlocked or not (only a broken one is "the way out is
    open") - growth makes a failing hive's doors fall for that reason, where unlocking them would be the lighter
    change once the captive mind reads the lock.
  - **WP-02/WP-14 (route.py)**: `LegWalk._leg_hive` and `minor_hive` skip a dead hive, so anyone still inside one would
    get only the plain search (which cannot climb the decks); growth never lets a hive die with a woman inside it, but a
    visitor walking into a dead hive later meets the same - the router could keep a dead hive's graph for walkers.
