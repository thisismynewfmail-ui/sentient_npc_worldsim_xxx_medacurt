# Calling Carillon (`carillon`)

Status: built (wave D3, WP-D3.4); its row is `sentient/hollow/kspec/carillon.py`.

The Hollow call it Vesirn-Ohm, "the bells that move them".

## What it is

Sixteen hollow bone tubes hang from an oval ring of vertebrae in the open middle of the Bell-Well, each longer than the
last, so that their mouths wind down round the spine that carries them. A knuckled arm walks round that spine and
strikes them; what it strikes is pinned on a drum at the spine's foot. Whoever lies in a Hush Cradle while a pattern
hangs in the air learns it; whoever has learned it well enough gets up and walks where it calls. It holds nobody.

## Where and how

* **Place:** deck 1 (the Fold), the Bell-Well, one in every hive that has it. The drum stands on the floor; the ring hangs
  6 m over it, through the opening of the galleries' floors. The ring is an oval (1.64 m by 1.25 m) because the galleries'
  rails stand 2 m from the middle on either hand and 1.5 m before and behind.
* **Places and pose:** none.
* **Tended by:** Wrights (draw a wedge out, cut muffles away). A Keeper stands before the drum to have a pattern called.

## How it works

**The patterns.** Seven: work, sleep, the arches, the ring, the troughs, the station, stillness. Each is a row of two to four
pins in six bands, a hive's own for ever (`rows_of`); a pinned band strikes in its own stretch of the ring, twice round
(`seq_of`, 4 to 8 strokes, one every 0.45 s).

**The drum's day** (`ROUNDS`), in game hours into every shift: work 0, sleep 0.5, the arches 2, the ring 3, the troughs 4, the
station 5.5. The last three ring only in a hive that has such a place to call to.

**Learning.** A round hangs in the ears for four game hours. Whoever is in a Hush Cradle then learns that pattern at 0.04 a
game hour (0.02 beside a Consoler): `med.calls[pattern]`, 0..1. Anywhere else in the hive every pattern fades by 0.15 a game
day. Once she is free it goes faster, 0.35 a game day from the hour she got away (`settle`): after three days the bells are only
bells, even for somebody who knew them by heart. It is reckoned from the clock, so it makes no difference how long nobody saw her.

**Calling.** The Cantor gives an order the mark `call`; a Keeper walks to the stand and asks for the pattern of the place the order
names (`play`). It rings; each woman it was meant for who answers gets up and goes there herself, the six most urgent at most.
Only somebody who can get up is asked: held on this deck, awake, with no Keeper on his way to her and no failing body
(`kept`). The others stay on the Keepers' list, and neither the count nor the sap line knows of them.

    answer = 1.2 x strength x (hush - 0.2) - 0.4 x resistance - 0.3 x fear, over 0.3 she goes

and nothing at all under hush 0.35 or a strength of 0.3. Each grille it lifts costs the sap line 0.002. With less than 0.25
in the line no grille lifts: its rounds still ring and teach, but nobody is called and the Keepers lead by hand.

**When it cannot call** - wedged, its spindle locked, no power, broken, the sap line under 0.25, or the alarm at 0.4 - every order waiting for it
loses its `call` and a Keeper leads her by hand. Nobody goes hungry for it. As the alarm passes 0.4 it rings one round
of stillness, which calls nobody anywhere, and then keeps still.

**A round moves nobody.** The drum's own day is for the ears in the cradles; feet follow only an order.

**Whoever sees it.** A woman held in its hall has a word for it the first time she sees it at work (`sight.carillon`), and keeps
the memory; everybody on the deck hears its bells.

**Noise.** A scrambled drum, or a pattern with a single stroke on a muffled tube, still rings; nobody knows it, learns it or comes
to it. One bound chime spoils every pattern that strikes it.

## The player's hands

| what | how | what it does |
|---|---|---|
| lock the spindle | a hold at the drum | the drum stops for 60 s, then pulls itself free |
| wedge the striker | a hold while the spindle is locked | no calls, no rounds, no teaching, until a Wright draws the wedge |
| muffle a chime | a press, any of the sixteen | that tube is dead and every pattern that strikes it is noise, until a Wright cuts it free |
| scramble the drum | the pin lock (three rows of six) | 24 game hours of noise, then the pins are set again |
| looks | glow, the peal's volume, three presets | nothing but its look, and how loud you alone hear its peals |

No control rings it. The panel shows the next call and how many would get up for it (nobody for a round, for noise, on a dry sap line or for a silent
drum), the score, the strokes of the next pattern by the chimes' numbers, which chimes still ring, what the hive's captives know,
how many would get up for each pattern as things stand now, and the walks it has made. Its list of those in hearing says of each
whether she walks or stays, or what keeps her: out cold, too far (another deck: the usual learner, in her cradle), loose, not
here, carried (a failing body), led (a Keeper is on his way), on her way already. What it promises and what a peal does go by one
rule (`bar`, `kept`).

## What it never does

No pull under hush 0.35; resisting costs her nothing; it sends nobody anywhere the Cantor did not already have a safe place
for; what it taught fades; the player can stop its calls but never play one.

## The row

| | |
|---|---|
| block | 567 `hdev_carillon` "Calling Carillon", cube, light 4 |
| decks, halls | 1: `bell_well` |
| tier | B |
| places | none: a fixture |
| power | 0.005 idle, let go second when a deck runs short |
| makes a game hour | nothing |
| uses | sap 0.002 a grille opened by a call |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says | what the model does |
|---|---|---|---|
| `wedge` | 0 | the striker wedged | a long wedge of bone stands between the drum and its right horn, the pull's light is dammed there, and overhead the arm is shut in the middle of its swing against a tube it has pushed out of line; a peal under way ends there |
| `muf` | 0 | tubes muffled (16 bits) | those tubes are bound in dark sinew, their glyphs out |
| `scr` | 0 | the drum scrambled: 1, and twice the eighteen places of its three rows as the hand left them (the first the lowest) | the loose pins are out of their sockets, some askew, some in the trough, and the three rows are the hand's |
| `call` | 0 | calls (a counter) | read with the `hollow_peal` effect, which carries the strokes |
| `still` | 0 | 0 free, 1 its spindle caught, 2 the alarm's stillness | 1: a pawl of bone on the left horn drops into the disc's teeth and the drum rocks against it; 2: once its round is struck the drum stands, the arm folds against the spine and the draught in the tubes dies down |
| `clue` | 0 | the pins' places | the three rows a hand may shift, pinned on the drum as they stand |

In a peal the arm goes from tube to tube in the order of the strokes and the drum turns a sixteenth for each. The pull runs up the
tendons as a light that leaves the drum before the hammer falls and is at the collar as it does - one for every second stroke, so
that it passes no point more than twice a second. The light on a struck tube climbs its shaft, burns and fades in two seconds while
the tube swings; at rest the signs are dim. A few dim signs up the spine and on the ring keep its outline at night, near and far.
Without power, or switched off, nothing in it moves. One tube is splinted, one was grown again in black at its middle: no two
are alike. It stays inside its triangles (14,000) with every tube bound.

It makes nothing that a rail could carry, so its KIND names no `in` or `out`: what goes in is the score on the drum, what is made
of it is the pull that climbs the spine, and what leaves is the peal overhead and whoever gets up for it.

Its files: `sentient/hollow/kspec/carillon.py`, `sentient/hollow/dev_carillon.py`, `sentient/hollow/klines/carillon.py`,
`web/js/hollow/kind_carillon.js`, `tests/kinds/carillon.py`. The design: plan.md WP-D3.4, controls.md 4.1.5, client_arch.md 6.5,
integration.md 2.1-2.3 (docs/factory-design/design/).
