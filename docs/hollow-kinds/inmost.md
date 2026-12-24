# Inmost Heart (`inmost`)

The Hollow call it Ithouveth-Ohm, "the heart within the heart".

## What it is

The hive's great heart, hung in the Vital Column in the middle of deck 2. It drives the heat main: warm amber sap that
carries the engine deck's waste heat to every hall that works warm. It beats with a woman's pulse. She reclines on a
rigid ribbed bone couch that stands in the heart's open valve, the front of it out before the wall, dressed, her feet on a
rest and her wrists in two soft bands that only read her pulse. Seen from the side her whole body is in front of the wall,
and nothing closes round her.

So her state becomes the hive's. A calm, rested woman gives a full, slow pulse: warm halls and patient units. A
frightened one makes the beat flutter: less warmth, and quicker, sharper-eared units. The hive's interest is therefore
her rest, and she is the best kept woman in the factory. Holding calm on purpose while the alarm sounds is resistance.

## Where and how

* **Place:** the middle of the Vital Column on deck 2. The landings of decks 2 and 3 look onto it, and each has a console.
* **Place and pose:** 1, `inmost`: reclined, forearms on the arms of the couch, feet on the rest. She faces the landing.
* **The model:** an askew heart of muscle about 6 wide and 7 high, bound in chitin bands on a keel of vertebrae; four
  vessels from its crown into the deck above, and eight cable stays from its bands to the shaft.
* **The open valve:** an angular frame of bone about 2.4 wide and 2.6 high with three pointed cusps and bolts, the bands of
  the heart clamped into it. Its three stiff leaves are folded back on chitin hinges like doors. The couch stands in the
  valve's frame on a bracket of vertebrae that runs to the landing, braced to the keel. Behind it is a shallow, rigid, dark
  back wall with bone ribs, and the chordae: taut cables from a bar on that wall to the cusps, two of them to her cuffs. A
  bead of light runs from her wrists along each before the stroke.
* **The rest:** a branch of the main arches over the gap to the console on the landing, and a front of light goes down the
  arteries with every beat.

## What moves it

* **Flow** eases (30 s) toward `0.4 + 0.6 x the deck's calm x (1 - her fear) x how rested she is`.
* **Temper** eases (120 s) toward `0.2 + 0.4 x (her fear + the alarm) x (1 - 0.7 x her hold)`. Sentinels hear at
  `1 + 0.2 x temper`; units take `1.2 - 0.4 x temper` of the time to decide.
* Both are in closed form, and a long step out of the world is cut at whatever falls due inside it (she comes, she is set
  down, the muscle takes up her beat, the main runs full, a Keeper's visit), so it equals many short ones.
* Its conduit gives light cells: 0.125 a game hour x flow. The one in the tray is seen: it rises out of the
  socket on the console when it is full, and is lifted off when it is taken.
* **It idles for her** at flow 0.25, and gives no cells, while she is worn out (energy under 0.3, until 0.35) or her body
  is failing. It goes on reading her: the beat, the temper and the panel stay true to her.

## Her stay

* **In:** only through the full gate: rested, fed, warm, nerve 0.5 or more, held two days.
* **Session:** at most 12 game hours, or until the Cantor hands her over. Two game hours of high fear also ask for it.
* **A handover:** the muscle beats alone at 40 a minute for 60 s and flow eases toward 0.25, until the next woman is in.
* **Taken out by anyone or anything else**, also while a Keeper is on the way to her, and also when her own
  body fails and the hive's floor lays her in a cradle: the heart stops. Flow falls to 0.1, the Hollow freeze for a few breaths
  and then decide more slowly (x1.2) for a game hour, and the alarm rises if someone lifted her out. No captive is touched by it. The comfort lamps warm the
  wards. Nobody is laid here "at once": the next woman passes the same gate.
* **After a stop** a Wright braces the muscle, or in half a game hour it takes up the new pulse by itself.

## Who tends it

| chore | caste | when | at |
|---|---|---|---|
| `keep` | Keeper | 4 game hours since the last visit | the console: water and gel sent within her reach, a blanket over the rest |
| `bleed` | Wright | the main frothing or bled | the air cock's wheel on the console |
| `restart` | Wright | she is in and the muscle has not taken up her beat | the console, leaning in between its horns |

A unit's hand works at these points of the machine, never on her.

## The panel

* **Held:** her pulse as a wave and a gauge, what moves the heart (calm, fear, rest), her will, the session's clock.
* **Machine:** the heat main as a flow chart, the four valves, flow over the last minute and ahead, the main's state.
* **Hive:** heat on each deck, the temper and where it is going, her care and the gate for the next heart.

| verb | class | what it does |
|---|---|---|
| `speak` | care | four phrases; she hears a person's voice and is less afraid |
| `cut` | release | "Lift her out of the heart", a 3 s hold: the heart stops with her |
| `free` | release | the framework's way out, the same and at the same cost |
| `cock`, `closecock` | sabotage | bleed the main: open the air cock, wait 8 s for the froth, close it: flow 0.2 at most for 2 game hours, or until a Wright mends it |
| `tap` | loot | one light cell, once a day: the one standing in the console's socket, else one drawn up out of the hive's battery; refused while the battery is down to what the care of the wards needs |
| dial `warm` | care | the couch 36.6 to 36.9 C, up only: her fear and her stress ebb a little sooner |

Looks: the artery glow, how loud its beat is, and three presets (Hive, Deep, Quiet). There is no lock.

## Her mind

| mode | reads as | she |
|---|---|---|
| `rest` | calm | lies still and lets it follow her |
| `hold` | resisting | only with the alarm in her wrists: keeps her breath slow on purpose; the only will flag, and what it keeps off the temper is on the panel |
| `flutter` | urgent | hears her own fear come back from the walls |
| `drift` | quiet | half asleep to the beat |
| `listen` | calm | works out what it does after she does something |
| `despair` | the common one | |

Events: `alarm` (it reaches her through the bands), `handover` (the couch was still warm), `phrase`. Lines are in
`sentient/hollow/klines/inmost.py` under `inmost.<mode or event>`.

## Light and sound

`hollow_heart` fx with `what` = `stop`, `shock` (her fear crosses 0.6), `restart` or `handover`. The ambient record adds
`bpm` and `steady`, and the renderer's `sig` gives the walls and conduits the beat, so the whole hall moves with her
pulse. Glows ease and never strobe: the arteries stop swelling with the beat once it is fast.

## What it never does

Nothing is shown or done to frighten her. Nothing is done to her body: the bands read a pulse. The valve's leaves never close.
She is an adult, always. The shock of a stop falls on the hive alone.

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

How the rates are read: flow and temper at their full, lumen at flow 1; it moves the engine deck's waste heat and uses none.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `bpm` | 2 | the beat, 40..140; 0 while it is stopped |
| `fl` | 0.05 | flow, 0..1 |
| `tp` | 0.05 | temper, 0..1 |
| `ho` | 0 | a handover |
| `stop` | 0 | stopped |
| `bleed` | 0 | the main bled |
| `cell` | 0 | a full light cell stands in the console's socket |

Its files: `sentient/hollow/kspec/inmost.py`, `sentient/hollow/dev_inmost.py`, `sentient/hollow/klines/inmost.py`,
`web/js/hollow/kind_inmost.js`, `web/js/hollow/pose_inmost.js`, `tests/kinds/inmost.py`. Its checks:
`python3 -B tests/test_hollow_kind.py --kind inmost`.
