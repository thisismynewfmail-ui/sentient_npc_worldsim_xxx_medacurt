# Galvanic String (`galvanic`)

The Hollow call it Khaessa-Iru, "the strung". Block 507, the Coil Hall on deck 3 (the Engine Deck), eight places.

## What it is

Eight half-shells grown along one black cord. Eight women sit in them, a knuckled
arm of bone at either side of each, on it a quilted, sealed brine cushion for her sleeved forearm and a resin plate for
her palm. Each of them is a cell, and the eight are wired in series: **the voltage adds, and the
weakest cell sets the current for all**. The hive draws the deck's power from the line, so it runs as strongly as the
most tired of them. A light runs along the cord from shell to shell to a man-high pile of discs; where a cell is open
the light stops.

She feels nothing pass. The current is far too faint, the brine is sealed, her sleeves stay dry. What she feels is
time: hours of sitting still that leave her as tired as a harvest, and the knowledge that everyone can see whose seat
the bone arrowhead hangs over.

## What each part shows

| part | says |
|---|---|
| the light on the cord | the current (`cur`); it runs up to the first open cell and stands dull there; with nobody in circuit or the switch up there is none |
| the plates of a column between two shells | the voltage: each column has one plate more than the one before it |
| the lit edges in a shell's split and at the far side of her palm plates | that cell's quality (`q`) |
| the arrowhead on the rail | it hangs over the weakest cell |
| the metal plate at a shell's foot | her bypass: lying across its contacts she is bridged (`br`), standing up she is a cell |
| the twin-bladed switch on the middle column | the string itself: `on` |
| the pile, its lit gaps and arcs | the charge (`pile`) |

No light is ever drawn at her, in her or on her, and nothing in her pose follows the current. What her pose shows is what
she does: refusing, she draws her hands back into her own lap and lifts her head; sharing, she turns to the neighbour whose
weight she takes; spent, she sinks.

Two colours are the player's to set under Looks: the cable's glow (cord, columns, shells, pile, membranes) and the arcs'.
A cable left at its default takes the device's own glow colour.

## The rules

* **Quality** of a cell is her stamina less what strain takes over 0.5 (`panel_math.galvanic_q`).
* **Power** = 0.075 x closed cells x the lowest quality, times salt, water, the nerve relays and the hive's
  rhythm   (`panel_math.galvanic_power`). A perfect string gives 0.6.
* **Water**: what the cisterns leave it (they serve it only over their reserve) is a factor of its own. Under 5 % the gutters
  are dry and the string stands open until they are back over 30 %; dry, it still asks for its water.
* **What it takes**: strain +0.06 a game hour, energy -0.03. Over strain 0.5 the draw tapers to a quarter; at 0.7 her
  cell **shunts itself**: the string goes on without her and she only rests there (-0.02 a game hour). She leaves for
  the Somnarium at strain 0.6, or when her energy is under 0.12. All of it is in closed form: a day in one step is a day
  in seconds.
* **Sharing** (her will `share`): she takes a fifth of her weakest neighbour's load onto herself, and the neighbour has
  that much less. The sum stays the same; who carries it does not.
* **Refusing** (her will `open`): one woman who takes her palms off stops the string for all eight. All eight rest while
  she holds it. Bridging or freeing her does not put the other seven back at once: it stays dark for another game hour.
  The others see and hear the light go out; she who did it is not told of it, so her own act never frightens her out of it.
* **Out of the world** wills are not read: the line helps both neighbours by halves, and refusals cost 3 % on the whole. A woman let
  go out of the world is as tired as one let go in it: her hours are kept and settled when she is met.
* **The pile** fills while the string runs and the deck is not short, and drains in minutes when it drops.
* **A stopped string** is closed again by a Wright's hand only, for 0.2 of the hive's charge; with no charge the pile
  seeds itself after six game hours; the chore is not offered while the switch could not catch. So a hive is slow to restart and never stuck.

## At the panel

* **Her cell**: strain with its two marks, quality, what she carries for others, in words what she is just now.
* **The line**: eight cells in series, the light on the cord, the plates, what limits it.
* **Warm the cushions** (34 to 38 C, only up): eases the draw by up to a fifth and keeps half the heat the deck gets.
* **The quiet way out**, nobody hears it: open the bypass cover, lay metal across (a piece of metal or a chitin plate;
  it is used up), close the cover - she is bridged and the string runs on with seven - lift her hands, unstrap her.
* **The loud one**: *Open the string* throws the knife-switch. All eight stop, the pile spends itself into the floor, the
  deck lives on its bank. The hive hears it.
* **Tap the pile**: a lumen cell, for a quarter of the charge. It never raises the draw on anyone.

No hand of the player's ever closes the switch, opens a bypass again or puts a woman back in circuit.

## Who tends it

Wrights: they close the switch, mix fresh brine when the hive's line is under 0.5 (salt 1, water 2), and in a service
put the cushions back to 34 C and find the player's metal in the bypasses. Their hands go to the middle column, never to
a woman. The Cantor staffs it when a deck runs short.

## The row

| | |
|---|---|
| block | 585 `hdev_galvanic` "Galvanic String", stool, light 5 |
| decks, halls | 3: `coil_hall` |
| tier | A |
| places | 8, pose `galvanic` |
| release | "Unstrap her" |
| power | makes it |
| makes a game hour | power 0.075 a closed cell at quality 1, heat 0.05, lumen from what the decks leave over |
| uses a game hour | salt 0.02, water 0.1, a running string; charge 0.2 a restart (paid by the chore) |
| holds | adds room for lumen 20 |
| wanted most by | the labor doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `on` | 0 | the switch closed |
| `cur` | 0.05 | the current, 0..1 of a perfect string's |
| `cells` | 0 | the closed cells (8 bits, seat 1 the lowest) |
| `br` | 0 | the seats bridged, shunted or empty (8 bits) |
| `open` | 0 | the string stands open |
| `pile` | 0.1 | the pile's charge, 0..1 |
| `q` | 0.1 | [8] each cell's quality, 0..1 |

Her snapshot carries `drn` (how far down she has slumped, 0..1) and `up` (the light runs past her).

## Files

`sentient/hollow/kspec/galvanic.py` (the row), `sentient/hollow/dev_galvanic.py` (the rules, one function each; the
panel), `sentient/hollow/klines/galvanic.py` (what she says and thinks), `web/js/hollow/kind_galvanic.js` (the machine;
one table of lights planned once a side), `web/js/hollow/pose_galvanic.js` (how she sits; `PLATE`, `SEAT` and `STEP` are
the numbers both share, and `body_at` uses the same seat), `tests/kinds/galvanic.py` (its own checks). The design:
plan.md WP-D1.3, controls.md 4.3.1, client_arch.md 6.23, economy_minds.md 2.5.1 (docs/factory-design/design/).

The row is built facing east or west: which end the pile stands at is read from the places (`variant`), and the kind has a
model for each.
