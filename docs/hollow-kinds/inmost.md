# Inmost Heart (`inmost`)

Status: planned, wave D1 (WP-D1.1). Its row (`sentient/hollow/kspec/inmost.py`) is a stub with `live=False`: no hive
builds one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this
page with how it works.

The Hollow call it Ithouveth-Ohm, "the heart within the heart".

## What it is

The hive's great heart, beating in the middle of the deck. A woman reclines on a ribbed bone couch at the root of its
chamber, and it keeps her pulse: while she is calm it pumps warmth to every hall, and when she is afraid the whole hive
stirs.

The hive's great heart pumps warm amber sap through every wall - the heat main that carries the engine deck's waste heat
up to every process - and it beats with a woman's pulse. She reclines on a rigid ribbed bone couch at the root of its
inner chamber - a chamber that reads as a heart's, with valves, chordae drawn taut like cables and trabecular ribs, and
nothing closing round her; outside, glistening red-black flesh bound in chitin bands and veined with green arteries
contracts at her pulse, bulges travel along the conduits through the decks, and the beat is heard on every deck, louder
toward the centre. Through its beat her state becomes the hive's: a steady, calm pulse pumps strongest (warm processes)
and makes a slow, patient hive; fear makes the beat flutter - less heat delivered - and the whole hive quick and
sharp-eared. So the hive's interest is her rest: she is the best-kept woman in the factory. Holding calm on purpose when
the alarm sounds is resistance that slows every unit. The Cantor rotates her by a handover (the heart idles on its own
beat for a minute); lifted out without one, the heart stops: every unit freezes for a few seconds, then the hive
stumbles until a new heart beats - and a new woman is seated only when one passes the full gate (rested, fed, warm,
nerve 0.5, held two days); meanwhile the comfort lamps keep the wards warm.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the middle of the Vital Column: a heart of flesh about 6 wide and 7 high in
  the column, its bulk dropping into deck 3; railed landings on decks 2 and 3 look into it; its conduits run up to the
  Lung and down to the engine halls.
* **Places and pose:** 1, reclined (on a ribbed bone couch at the chamber's root, arms at her sides, wrists in soft
  pulse-cuffs that only read her pulse).
* **Tended by:** the Cantor (chooses her; guards the column when the alarm is high), Wrights (bleed the main back,
  restart the muscle), Keepers (keep her rested, fed and warm).

## What it never does

Nothing is shown or done to frighten her - the hive gains most when she is calm, so its interest is her rest; she rests
on a rigid bone couch and nothing closes round her (no sac, no sling); sessions at most 12 game hours, ended by a
handover; the heart-shock is bounded (seconds of freeze, an hour of slower decisions) and touches no captive.

## The row

| | |
|---|---|
| block | 582 `hdev_inmost` "Inmost Heart", cube, light 6 |
| decks, halls | 2: `landing_d2` |
| tier | A |
| places | 1, pose `inmost` |
| release | "Lift her out of the heart" |
| power | 0.02 a place at work, let go fourth when a deck runs short |
| makes a game hour | flow 1, temper 0.5, lumen 0.125 |
| uses a game hour | nothing |
| holds | a tray of lumen 1 |
| wanted most by | the choir doctrine |

How the rates are read: flow and temper at their full; it moves the engine deck's waste heat and uses none.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `bpm` | 2 | the beat, 40..140 |
| `fl` | 0.05 | flow, 0..1 |
| `tp` | 0.05 | temper, 0..1 |
| `ho` | 0 | a handover |
| `stop` | 0 | stopped |
| `bleed` | 0 | the main bled |

Its files: `sentient/hollow/kspec/inmost.py`, `sentient/hollow/dev_inmost.py`, `sentient/hollow/klines/inmost.py`,
`web/js/hollow/kind_inmost.js`, `web/js/hollow/pose_inmost.js`, `tests/kinds/inmost.py`. The design: plan.md WP-D1.1,
controls.md 4.2.8, client_arch.md 6.20, integration.md 2.1-2.3 (docs/factory-design/design/).
