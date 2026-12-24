# Galley (`galley`)

The Hollow call it Kaeirax-Rau, "the rowing dark".

## What it is

A hull turned inside out. Eight crowned women sit on bone benches in two rows, facing the drum in the hull's head, and
pull eight bone oars through oarlocks strung with sinew. The oars drive one crank, and the crank pumps the sap: the pressure that
works every seal-door, every grille lift of the Shelf Wards and every iris of the Throatways.

They row in the dark to hold their own prison shut. When they slow, the doors go slack.

## Where and how

* **Place:** deck 3 (the Engine Deck), the Galley Hall. The sap main leaves it for every deck.
* **Places and pose:** 8, `galley`: seated, dressed, feet on the plate, both hands on the oar, a strap of sinew shut before
  each (the loops: they hang open on an oar that is in). Even places
  are on one bank, odd places across the keel; the row beside, before and behind her is what she can feel and whisper to.
* **The model:** a spine of bone vertebrae rises out of the floor at the stern, arches over the benches and bows its head
  at the bow to hold the drum. Ribs and webs hang from it. One chain runs from her hands to the drum, and each link moves
  the next: oar, rack, rod, crank wheel, hammer. Four pumps on the keel under the rack lift the sap into two ribbed pipes
  overhead, which join at the stern and dive into the floor as the main. The sap stands in them as far from the stern as the
  hive's pressure reaches; past it the pipes are empty ribs. Take the pin out and the wheel runs down, the rod drops off the
  rack, and the oars swing loose.

## The stroke

* **One stroke, eight women.** Each has a time of her own; weak and tired arms come late, a woman holding back later
  still. Beside someone who sings, she comes true. The model, the pose and the panel all show the same lag.
* **The sap she makes:** 0.055 a game hour x (0.7 + 0.3 tone) x the crown's grip x her pull. Her pull is the drum's dial
  x (1 - 0.6 of what her will holds back). The Lung's rhythm multiplies the crew's.
* **What it costs her:** strain 0.065 and energy 0.055 a game hour at a full stroke, and sore forearms. A greased oarlock
  takes a tenth off; with cloth on her loom they ache less.
* **At energy 0.08** she slumps and the oar slides home by itself. An idle oar gives her strength back; at 0.35 it runs
  out again.
* **Spared.** While her body is failing, or once her shift is over and nobody has come yet, the oar is in and nothing is
  asked of her: the ledger, the panel, the tile and her own mind all say so. The same when she has fainted.
* **Holding back** makes the crown pulse: pain, never a wound. Padded, it bites half as hard and half as often.
* **Her shift ends** at strain 0.55 or energy 0.12: she goes to the Somnarium. The crown comes off with her.
* An uncoupled crank is never pulled. Out of the world the same rules run in closed form: she tires, the oar goes in, she
  rests, it comes back; a faint out there passes in half an hour.

## The sap, and what hangs on it

| sap | the hive |
|---|---|
| 0.5 and more | doors hold, grilles lift for a call, irises close on the beat |
| under 0.5 | doors unlock slowly |
| under 0.25 | **any seal-door can be forced**; grilles are too heavy to lift, so Keepers lead women out by hand |

Going under 0.25 is heard on the benches first: the rowers hear the rams sigh, and a true rumour, `door`, starts with the
first of them and travels as talk does. No captive is touched by it. (What the doors do about it is the economy's: the
Galley moves the main, `hive["doors"]` carries `slack`.)

**The relief valve** is the player's best friend. Crack it, wait 6 seconds until the hiss is one long note, and open it:
the main falls to 0.2 for a game hour. The crack alone grows shut in time. The clue lines on the panel say all of this.

## The panel

* **Held:** the eight places, her vitals, the load on her, her arms, her own oar as a wave, what she is doing.
* **Machine:** the drum, the crew round the crank, pull and lateness bench by bench, how well they row together, the main
  as a flow chart.
* **Hive:** sap over the last two minutes and ahead, and what the doors, grilles and irises do about it.

"Load on her" weighs the stroke by what she has left: 0.5 for fresh arms at a full stroke, 1 at the end of a shift.

| verb | class | what it does |
|---|---|---|
| `ship`, `shipall` | care | an oar drawn in, or all of them: nothing is asked of her until a Wright's round runs it out |
| `wrap`, `grease`, `pad` | care | cloth on her loom, grease in the oarlock, cloth under her crown |
| `speak`, `tap` | care | five phrases; three knocks on the oar, felt through the wood |
| `crown`, `free` | release | ship the oar, prise the crown off (2 s), slip the loops |
| `rise` | release | with a hive sigil and every oar shipped: all eight at once |
| `crack`, `openv` | sabotage | the relief valve |
| `uncouple` | sabotage | the crank off its shaft until a Wright comes, or 2 game hours unseen |
| `roll` | sabotage | a lock of three rings: the roll says full, and nobody new is seated for 2 hours |
| dial `stroke` | care | the drum slower, never faster than the hive's |

Looks: the drum's glow, the sap's hue, the oarlocks and pumps, the hull's breath, and what you hear of the drum and the oars.

## Who tends it

A Wright couples the crank again (`restart`) and, on a round, sets the drum back and runs the oars out. All of it is
done at one lever, on a root of its own beside the stern, where the hall gives a unit room to stand: down while the crank
is on its shaft, thrown back when it is off. Never on her.

## Her mind

| mode | reads as | she |
|---|---|---|
| `row` | common | lets the drum have her arms (only with an oar in her hands and the crank on its shaft) |
| `resist` | resisting | holds the oar back; the only will flag; the same condition |
| `rest` | quiet | the oar is in, or the crank stands: her hands in her lap |
| `slump` | quiet | folded over her knees |
| `whisper` | talk | across the keel, bench to bench |
| `sing` | hum | the stroke, very low: it pulls her neighbours true |
| `call`, `despair` | the common ones | |

Events: `white` (the crown burns), `stroke`, `time` (the oars bite together), `unship`, `ship`, `slack` (the doors), `hush` (the crank
stops), `again`. Lines are in `sentient/hollow/klines/galley.py`.

## What it never does

She is an adult and dressed, always. The loops are soft. Nothing pulls an oar for a woman who cannot; a shipped oar asks
nothing. No verb of the player's makes a stroke heavier, longer or faster. Nothing lasting is done to her.

## The row

| | |
|---|---|
| block | 587 `hdev_galley` "Galley", stool, light 4 |
| decks, halls | 3: `galley_hall` |
| tier | A |
| places | 8, pose `galley` |
| release | "Slip the loops" |
| power | 0.005 a place at work, let go fourth when a deck runs short |
| makes a game hour | sap 0.055 a rower, heat 0.04 |
| uses a game hour | crowns 0 (lent, not used up) |
| in | strain under 0.25, energy over 0.7 |
| wanted most by | the labor doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sr` | 1 | strokes a minute |
| `sap` | 0.05 | the sap's pressure, 0..1 |
| `ship` | 0 | oars that are in, for whatever reason (8 bits) |
| `wr` | 0 | looms wound with cloth (8 bits) |
| `cpl` | 0 | the crank coupled |
| `rel` | 0.25 | the relief valve, 0..1 |

Her hold record carries `lg`, hundredths of a stroke behind the drum.

Its files: `sentient/hollow/kspec/galley.py`, `sentient/hollow/dev_galley.py`, `sentient/hollow/klines/galley.py`,
`web/js/hollow/kind_galley.js`, `web/js/hollow/pose_galley.js`, `tests/kinds/galley.py`. Its checks:
`python3 -B tests/test_hollow_kind.py --kind galley`.
