# The great works of a metropolis: The Descent

A city that has androids has a [reclamation works](recycling.md) to be rid of them in. A metropolis has one of these instead (`grand_reclaim`): a hundred and one blocks by eighty-nine, four
floors round a shaft, a hundred and twenty-four machines of fifty-five kinds, a hundred and seventy-four belts, rails, lifts and chutes between them. It is planned in worlds made since it exists
(town record `rev >= 2`), where the town digs itself a level bench big enough for it before the roads are laid (`city4.make_room`); older worlds keep what they had. Since `rev 3` every metropolis of
a new world has one ([below](#every-one-of-them)); before that it was one in four.

Two things make it different from the works of a city. **Nothing is kept.** There is no vault, there are no racks, nobody is stacked: whoever comes in at the front is on a wagon, in the pot, or
part of something within a quarter of an hour, and `tests/test_grand.py` counts. **And they are of use.** Besides cubes and bars it makes eight things of them, and the town has those in its shops,
on its walls and on its faces.

```
 T  +24   the Roundabouts > the Turnouts > the Bleeders > the Assessors > the Peelers > the Face Lifts        the Drying Ring, the Tailors, the Blue Tanks
             ^ three rails up through the roof of the hall                      | down the middle of the shaft
 M  +12      |                                                            the Window (the Master Console behind it)
             |      to the Rosettes | to the Frames, with care | under the Drop, into the box | on the Chandelier, over the Well | to the Pinning Bed
             |      the Voice Drawers, the Quorum Presses, the Choir Frame, the Handshake, the Row, the Stringers, the Maypoles, the Recruiting Bench
 G   0    three Weighbridges > Gantries, Strap Tables      the Teeth, the Walking Wheel, the Crankshaft, the Pinning Bed > the Calender > the Enamel Kiln     the Hammers, the Dock
             |                                                                | skips, down the slope
 F  -12   the Well; four Crucibles, each with its Ladle, Casting Wheel, Quench and Cage; the Boilers, the Lungs, the Dynamos
```

## Every one of them

A hundred and one by eighty-nine is a tenth of the town, so it comes first, and the rest gives way to it (worlds with androids, town record `rev 3`):

1. **Room** (`WorldMap4.make_space`, before any town has its ground). A metropolis reaches 168 blocks from its square, 138 where land is scarce. Whoever was about to settle too near one settles a little
   further off, on the nearest ground that is as good and leaves everybody else theirs - forty blocks, as a rule; if somebody cannot, it goes itself. One that would have hardly any dry land (`LAND`) looks for
   better further afield. Where there is none at all - a few islets, in the age of towers - it is a city. Whoever ends up far from where they were going to be is told what land it is (`_new_land`).
2. **A seat** (`TownPlanner4.find_seat`, `make_room`). Every place in the four quarters between the main streets where it fits, either way round, is weighed: dry, level, well out from the square, a street before
   the door, no river on the way. The best is dug level (`lie.bench`) and written into the town's record (`seat`). If no dry one is large enough the ground is made in the water: `fill` in the site, `WorldMap4.column`,
   `lie.drained`. Where dry land is dear that is what is looked for first, and the houses have the island.
3. **The town round it**. People who build round a square cut it out of its quarter and split the rest as ever (`_carve`); those who build by rule fit their grid to it (`_seat_lines`: it is two blocks by three).
   It is counted before anything else a town raises, its works quarter lies about it, and if water cuts it off a street is thrown across (`_led_to`).

`tests/test_metropolis.py` makes a dozen worlds and looks at every one.

## Where things are

| | |
|---|---|
| `sentient/androids/plant/grand.py` | the plan: machines, ways, posts, lenses, spots, what is public |
| `plant/grandflow.py` | `GrandPlant`: what a city's works does not do - a verdict for everybody (`verdict`, `routes`, `orders`), wares, steam, the skips, the loudspeaker, those who hang six at a time |
| `plant/stations2.py` | the thirty-one machines only found here; `WARES` and what is written on them |
| `plant/staff2.py`, `talk2.py` | the twelve who work only here, how they spend their day, what they say |
| `plant/control.py` | the master desk's half on the server (`Desk`) |
| `plant/fancy.py` | people who come in for one of the eight, and where they put it at home |
| `sentient/sim/made.py` | what the eight do, out in the world |
| `sentient/build/arch4/reclaim2.py` | the building round it |
| `web/js/android/plant/st2_*.js` | the thirty-one machines: `top` (the roof, faces, tanks), `rosette`, `heads` (voices, the choir, the Quorum Press), `hands` (cords, legs, the Crank Shop), `flat` (spreading, rolling, firing, packing), `room` (the Assize, the desk, the waking room), `deep` (the skips, the well, the Chandelier, the bay, the engine room, the dock) |
| `web/js/android/plant/busy.js` | what machines have in common that never stands still: a hand on a dial, a steam engine with its governor, rakes, rods of carbon, weights |
| `web/js/android/plant/desk*.js` | the desk: `desk.js` the window, `desk_eye.js` its lens, `desk_plan.js` the tower of four floors, `desk_words.js` |
| `web/js/android/frames3.js`, `errand_heads.js` | the bodies of the twelve |
| `web/js/kit/made.js`, `folk/hats.js`, `folk/wear.js` | the eight: six that stand or hang, a face and a breastplate on a body |

Two of its own Sinew Hoists hang down either side of the shaft, from the roof to the fire (`Descent.ROPES`; there is a lit square in each floor before them): step on and be hauled, the way one is
looking, up for the jump key, down for crouching; one lets go only where there is a floor (`player.js` `_hauled`). Those who work there climb them too.

When the plan is changed, a world that has one keeps up: pieces of the building nobody has touched are made anew, and in those somebody has (a block set down, a door left open) the unseen blocks of
the machines are laid again where the machines are now (`Plants.refit`, from `Grand.solid`).

An edge that ends on another waits for a gap; after six seconds the other one is asked for it (`Plant.give`). Steam from the boilers drives the presses and the hammers (`force`): stop them and
everything goes slowly.

## The Window

Everybody is held up to the glass of the control room, one at a time, and somebody says what they are for: `GrandPlant.verdict`. By rule that goes by what they are worth, by what is short, and by
the shares set at the desk (`routes`). By hand it waits for whoever sits there: Q W E R T Y at the desk, forty seconds each. *To be let go* sets them down on the bridge, on their own feet, and
nobody's.

## What they are made into

| | made by | what it does (`sim/made.py`) |
|---|---|---|
| **Second Face** | Face Lift, Drying Ring | worn over one's own: whoever sees you commit a crime has seen *that* face, and no guard knows you in it - but for those who know how you walk (`knows`) |
| **Carapace** | Tailor | the front of a chest, on straps; it turns a blade (`ai/combat.py` `ARMOR`) |
| **Throat Organ** | Voice Drawer, Choir Frame | seven throats: plays when asked, tells the hours by itself (crouch and use: not any more) |
| **Quorum** | Quorum Press | eight minds: asked, they say where the next one of those you know is |
| **Grasping Rail** | Handshake, Row | a fence with hands: it knows who hung it, and takes hold of whoever comes at them, of beasts, and of strangers at night. One that nobody hung takes hold of you - shake hands |
| **Sinew Hoist** | Stringer, Maypole | a rope that hauls whoever has hold of it, up or (crouching) down |
| **Gait Engine** | Walking Wheel, Crankshaft | four legs that walk into a coil; androids within seven blocks do not run down |
| **Relief** | Pinning Bed, Calender, Enamel Kiln | somebody, under glaze, two blocks tall, in twelve poses and colours. The eyes go after you. It says what it said last |

Each keeps whoever it was (`who`, `says`, `look`, `pin`), in the hand, on the shelf and on the wall. They are sold in the works' own shop (the shelf *Made here*), brought by its wagons to the shops of
the town and of the towns it trades with (`Trade.deliver`, `SOLD`), and stand about in the houses of a metropolis that has such a works (`arch4/interior.py` `MADE_IN`; the lot's spec says
`made`). People of the town come in for one, put it on, or carry it home and find a place for it (`fancy.Fancy`, `PutUp`); from then on it is something to do in that house (`ai/townlife_actions.py`).

## Those who only work here

The **Overseer** (speaks to the whole house and stands behind the glass), the **Stoker** (shovels), the **Gibbon** (goes about hanging from the rails, and from whoever hangs there), the **Shears**, the
**Hod** (carries heads), the **Looker** (has more lenses than it needs), the **Scribe** (last words), the **Mastiff** (finds whoever has got down), the **Maestro** (conducts the choir), the **Gleaner**
(what falls), the **Milliner** (tries faces on), the **Drayman** (the wagons). They are models of their own (`catalog.WORKS_ONLY`), in no factory's order book. Whoever is missing is put together again at the
Recruiting Bench, out of what has come in, and gets up from it as somebody: it is that very person who is built, piece by piece (`GrandPlant.on_bench`).

## The master desk

In the pod in the middle of the shaft (door from the bridge, floor M): use the console. **1-4, 0** the four floors and the tower; **Tab** the next page (machine, window, making, them, us, the book);
**arrows** the next machine; **Space** stop it, or go; **H** by hand, **G** one step; **F** follow whoever is in it, **E** out of their eyes; **T** the loudspeaker. On a machine: how fast, which of its ways,
what it can be told to do now (`WAYS`, `NOW`), let go of what is in it. On somebody: who they are and what they think, what is to become of them (`fate`), let them down: there and then if they hang on a rail or lie on a belt; when it has
done with them, if a machine has hold of them; and out of what would leave nothing of them (`control.ENDS`: the Chandelier, the press, the pot) in the middle of it, while it goes on with the others. The
lens then finds them on their own feet. On everybody:
belts, shares, orders, how many come in, a whole floor off. The staff notice.

## Looking at it

    python3 tests/plantground.py <data dir> meridian 200 grand      a world with one in it, at work
    python3 tools/plant_clips.py clips.json 1500 7 grand            it, recorded, for the gallery
    node tools/plant_gallery.mjs --clips clips.json --k rosette     a strip of one machine
    python3 tests/test_grand.py                                     the line, the desk, the staff, what is made, the page, the ropes
    python3 tests/test_plant_hall.py                                its light, floor by floor, and what is hidden behind one
