# WP-05 doc delta (plan 4.6) - for the phase closer; nothing here is applied by the builder

(Updated by the repair after the verification, `fp/wp05` @ `365907b`: the comfort kinds, RELEASE by the kind's own
shed, the dark deck's destinations, the attribution tags' effects and windows, loot's tags, the twin harness's deaths.
The builder's version is kept at `runs/wp05/repair/doc_delta_builder_a34f1d5.md`.)

## 1. `docs/hollow.md`

### 1a. The Files table (anchor: `## Files`, after the row for `logistics.py`)

Old (the row as it stands):

```
| `logistics.py` | conveyor belts, the gullet, vaults |
```

New (that row, then six rows):

```
| `logistics.py` | conveyor belts, the gullet, vaults |
| `economy.py` | a v2 hive's ledger: power per deck and its bands, the lines, the stocks, debts, the lumen care reserve, sabotage effects and their attribution tags, loot, the need vector, the `levels` message (economy_minds.md 2) |
| `beat2.py` | a v2 hive's beat, in the design's order (economy_minds.md 2.4) |
| `growth.py`, `background.py`, `ambient.py`, `social.py` | repair and growth, the background cursor and moves, the ambient record, social life - stubs the beat already calls (filled by later packages) |
```

### 1b. A new subsection (anchor: under `## Server internals`, after `### The Cantor and missions (cantor.py)`)

```
### The factory's ledger (economy.py, beat2.py) - v2 hives

A v2 hive (`hive["gen"] == 2`) carries `hive["eco"]` (economy.init_eco: lines, three deck banks and their bands, the
cisterns, 18 stocks, debts, study, the ambient record, the shift clock, growth and decline, missions, counters, the
attribution tags `sab`, line holds `hold`, the fallback flags `fb`) and `ledger`, `census`, `social`, `moves`,
`notes`. A v1 hive has none of it: every reader answers as v1 does (`hive["power"]`), and the v1 beat is unchanged
(tests/test_hollow_economy.py E11 pins it).

`beat2.run(H, hive, dtc, now)` is a v2 hive's beat: the settle and the dark deck's moves; reach (the Organ's voices,
weighed by rhythm and calm) and the alarm's decay; the devices at work (`background.cursor`); `growth.step`; the
missions and the hive's people out of the world; `background.moves`; the Cantor every 30 clock s; `ambient.update`,
`social.bg`; the gallery near the player; drift and escapes. Each step is guarded on its own.

`economy.settle` (once a beat, closed form in dtc, at most a game day):
* **Power per deck.** Need = a base (0.05 / 0.08 / 0.10 pu a deck by size) + every powered device's draw for whom it
  holds + its idle draw + the comfort lamps (the comfort kinds - Shelf Ward, Orchard, Somnarium, Consoler, Lavage, Hush
  Cradle, Vigil Lantern - keep whom they hold warm on floor lamps when their hall is under 0.7 heat, counted as care;
  any other kind's heat weight is a growth factor or production's own, never care). Supply = the walkers and Strings x the trunk (0.92 + 0.06 brine); the trunk runs through
  the engine deck, so while deck 3 is dark the lit decks run on the battery alone. The battery (`hive["lumen"]` whole
  cells + `power.lumen_f`, 0.05 pu-gh a cell) covers a deficit in proportion, capped at 0.10 + 0.05 a String - care's
  share uncapped. Care first: care in full, the rest in proportion to need. Bands: FULL >= 0.6, DIM (rates x P / 0.6),
  SHED (shed <= 2 idle, drawing nothing; the doctrine's own kinds one band higher), RELEASE (one device a beat lets its
  women go, by the kind's own shed, lowest first, the doctrine's own kinds last within their band; care kinds and
  spring-held niches hold), FAILED (< 0.05: the deck's powered holders let
  go on every dark beat, kinds that make power never do). A dark deck lights again by a black start (a Wright's spark:
  charge 1.0 -> the bank at 0.2), by the wheel's own walkers (deck 3), or - decks 1 and 2 - an hour after deck 3 has
  stood lit. `hive["power"]` stays the mean of the banks for v1 readers.
* **The lumen care reserve** (audit D3): 6 game hours of every deck's care load, sized as if the halls were cold. Only
  care draws it: the battery's other discharge, lumen eaten by devices and lumen loot stop above it. A dark deck's care
  kinds and its wards' lamps run from the cells, so its women stay warm; within an hour every woman of a dark deck (held,
  penned or set down loose there) is moved to a lit deck - a failing woman to the recovery kinds that treat her, anyone
  else to the kind she was in (a berth to a berth) or a ward, never to a recovery kind she does not need - out of the
  world at once, in the world by a Keeper's order; with no ward free a woman loose or penned goes to a lit pen, a woman
  held in a device keeps her reserve-fed place until one frees.
* **Lines.** Stored (sap, pneuma, charge, brine; the cisterns in units) integrate what their makers make less their
  leaks; their per-event uses (a door cycle, a capsule's trip, a launch, a black start) are drawn when they happen.
  Instantaneous (torque, rhythm, flow, temper, nerve, calm and heat per deck) follow who works now. A line no built
  device makes keeps its founding value. Heat: made by labour and fevers, delivered by the Heart's flow, shared by need.
  The cisterns: drinking first and never stopped (a debt when dry), the processes down to a 15 % reserve, the vines
  first to stop.
* **Stocks.** Care is drawn first and in full (what the bank lacks becomes a debt, paid first by the next production,
  the need 1.0 while it stands); every other consumer of a short stock gets the same share. Producers put what they make
  in their own work (`economy.put`; the vine's gel and the cradle's resin are put by the settle until their modules do).
  Caps: a base plus every built device's stores; the excess is spilled and counted.
* **Multipliers** (rhythm, perfusion, anatomy, hands, upgrade, calm, heat, fault) multiply a device's rate, clamped to
  0.6..1.4; tone and grip weigh each worker. `economy.rate(hive, dev)` = satisfaction x power factor x multiplier.

Sabotage and loot: `economy.sabotage(H, hive, dev, key, by)` applies one effect of integration 3.9's grammar (stop,
jam, break - only an empty device -, line_zero, nerve_zero, stock_spoil, stale, lockout, false_sum, freeze:census,
shift_cut; `arg` names an `@deck` effect's deck) and raises no alarm (the panel's `raise_alarm` is the one door). Every
effect - and every loot - writes attribution tags on what it touches (`eco["sab"]["line:<k>" | "deck:<d>" |
"stock:<r>"] = {until, by, dev, eff, t, of}`, `of` listing every effect behind the tag; `economy.tagged`), and an effect
on the trunk's power (a power maker stopped, jammed or broken, a trunk line zeroed, a grounded nerve under the crowned
walkers, lumen looted) tags every deck. A tag lives while any effect behind it stands - its device still down, a hold
it left still on, a stock or a refilled line not back where the effect found it, the shift clock still cut, a deck
still below the band it had (dark: until it is lit again) - and half a game hour more. A restart
(`economy.resume(dev, hive=)`) and a Wright's service (`economy.mend`) undo what 3.9 says they undo; a water hold never
takes the cisterns under their drinking reserve. While a tag stands, the shortfall is the player's work: it is met by the aliens' own fallbacks, published as `eco["fb"]`
(Drones carry water, the comfort lamps warm the wards, a Wright black-starts, a Keeper hand-turns the wheel, Drones
carry trays, Keepers walk, Wrights crank the grilles), and never by a relaxed gate - `economy.care_critical` names only
the hive's own droughts. A stale reading or voice never brings her back for another session. `economy.take_loot` gives
the items of integration 3.6 from the bank, a tray, the battery or the hoard; lumen only above the care reserve, gel,
salt and haem only above theirs and never under a care debt.

Knowledge (the ledger's grades, reflex, anatomy, mimic, lexicon per town, reckon, hands per skill, gel_q, home per
town) lives in `eco["study"]`: a knowledge kind raises it with `economy.learn(hive, key, amount, sub)` and its readers
read `economy.study(hive, key, sub)`, 0..1.

For panels and the browser: `economy.view(hive)` (lines, banks, bands, stocks with caps, debts, reserves, tags,
fallbacks), `economy.needs(H, hive)` (the Cantor's need vector, 0..1) and `economy.levels_msg(hive)` - the `levels`
message `{t: 'hollow', kind: 'levels', hive, pw, band, tq, sap, water, pneuma, haem, gel, serum, resin}` in steps of
0.05 (none for a v1 hive). A surface device (deck 0) and a v1 device read deck 1 (`economy.deck_index`).
```

## 2. `docs/testing.md`

Anchor: the suite table under `## The suite`, after the row for `python tests/test_hollow_safety.py [seed] [--unit]`.

New rows:

```
| `python tests/test_hollow_economy.py` | ~1.5 s | a v2 hive's ledger on stand-ins (economy.py), no world: the settle's closed form (one 1200 s beat = 1200 of 1 s = 20 of 60 s within 1 %, the bands on the same side); the five power bands per deck (DIM's factor, SHED idling the shed kinds, RELEASE one device a beat lowest shed first with care holding, FAILED on that deck only and on every dark beat, the black start, the wheel's own climb, the trunk) and care first; the battery (discharge = the deficit, capped but for care, cells exact, recharge only with a String, step-size independent); rationing and debts; heat and the comfort lamps; the stored lines, the cisterns' reserve and the fallbacks; multipliers; every sabotage and loot key of integration 3.9 with its attribution tags and no alarm, and their windows and undo paths (a second effect keeping the first's, a power effect tagging every deck it starves until it is back, a cut vein, a bled pawl, a refilled line, the cisterns' reserve, the shift clock); RELEASE by the kind's own shed; no dead ends over the 47-kind design table; the v1 beat unchanged on a recorded run; the v2 beat's order and a game day of it; the lumen care reserve (every ward warm through a dark hive for 6 game hours, only the comfort kinds' warmth as care, a dark deck's women moved within an hour - a berth's to a berth, never a healthy woman to a Hush Cradle -, loot only above it); the harness's build_hive2 plan and its --out refusal; a tag's shortfall never care-critical; the v2 record, the levels message, deck 0 |
| `python tests/hivetwin.py --self-test` | ~1.5 s | the twin-hive harness (later suites use it for I-CARE): a stand-in hive copied twice, one copy with a lever pulled, every captive of the window's roster compared whether the hive still holds her or not (alive, med, blood, temperature, thirst, hunger, pain, hours held, exposure) and the hive's held women and planned hours - a harmful dial, a power cut the Cantor answers with more labour, a death out of the world and in it, and a woman gone from the roster with no way out are caught; a cosmetic colour, a reading and a woman who got away are not; an unlevered twin equals its base |
| `python tools/hollow_economy.py --size small --doctrine labor --days 1 --out <dir outside the repository> [--scenario ...] [--dt 50]` | ~1 s a game day | the balance harness (skeleton): a headless v2 hive on the stand-ins for game days; writes a JSON of short checks and a CSV a game hour; refuses an --out inside the repository |
```
