# The reclamation works

(Of a city. A metropolis has a [greater one](great-works.md), built of the same machines and thirty-one more; what is said here of how a machine works holds there too.)

Where androids end. In every generation-4 city, metropolis and industrial town that has androids (and was planned since this exists: town record `rev >= 1`)
there is one of these: a hall of 57 by 51 blocks, a pit under it, decks above it, and thirty-three machines that take in what walks up to the counter and give
back ingots, limbs, cubes and somebody else. Nothing in it is a prop. Whoever is on a hook is a person of the world, with a name, an owner, memories and a
view of what is ahead; what the machines do to them is done to them.

```
 street   counter > the Weighbridge > whole ones:  Rigging Gantry > Turnout > Bleeder > Assessor > Peeler ┐
                                    > heads, parts: Strap Table > Separator ──────────────────────────────┤
                                                                                                    the Arbiter
          the Unmaking Frame < worth it (ru)      the Crucible < metal (rf)      the Drop < too many (x) ──┘  the Vault < heads (h)   the shop < limbs (g)   the Points < the rest (tr)
             limbs > the shop       trunk > Harness Puller > the Points > the Teeth > Magnet Drum > Bucket Hoist > the Crucible > the Ladle > Casting Wheel > Quench > the Cage > the Drop Hammer
             head > the Vault > Oculist > Last Reader > Lattice Lift > the Jaw > the Teeth                     > the Compactor > the Stack
          the Second-Hand Bench: a head from the Vault, a body and four limbs out of the bins; on its feet again, in the shop at the front
```

## Where things are

| | |
|---|---|
| `sentient/androids/plant/layout.py` | the plan, in metres: stations, edges (belt, rail, chute, tube, lift), decks, stairs, red buttons, staff posts, the hatch. Read by the builder, the plant and the browser |
| `sentient/build/arch4/reclaim.py` | the building round it, in the town's own materials; invisible hull blocks where a machine is solid |
| `plant/flow.py` | a plant at work: what is where, what moves, what each machine is in the middle of; saved with the world |
| `plant/stations.py` | the machines: what each is, what it does, beat by beat |
| `plant/cargo.py` | what goes through it: a small dict each, `{"id", "k", "at", "aid" or "part", ...}` |
| `plant/manager.py` | all plants of a world: near and far, a hand on a machine, the control board, blocks broken and mended |
| `plant/trade.py` | the two counters, tickets, and people of the town who bring the old one |
| `plant/staff.py`, `plant/talk.py` | the eleven robots who work there, and everything that is said |
| `web/js/android/plant/view.js` | the browser's half: tokens on edges and in stations, one `Station` per machine |
| `plant/rig.js`, `fx.js`, `sound.js` | what machines are built from: jointed arms, rams, chains, hoses; molten metal, sparks, steam; what it sounds like |
| `plant/st_line.js`, `st_sort.js`, `st_unmake.js`, `st_drop.js`, `st_small.js`, `st_fire.js` | the machines, `{make, step, beat}` each |
| `plant/cargo.js`, `act.js`, `doom.js` | an android as cargo: how it hangs, lies, stands; what it does with itself; what it does at the end |
| `plant/hall.js` | what lights the hall: the lamps, a map of what they reach, the sun through the roof |

## How a machine works

A station has ports. Something comes to the end of an edge, `takes()` says whether it may come in, it waits in `hold`, and `begin()` answers with

    name, seconds, [(when, what, with what), ...]

- a **run**. The server calls `beat()` as each falls due and `done()` at the end; the browser is told the same name, beats and seed, and moves the arms to them.
What is seen is what happens, when it happens: an arm that has been sawn through on the screen is off in the world. Names, orders and times are drawn afresh for
every run, so no two are alike; most machines have two to eight ways of doing what they do.

In the browser a station's `step(S, dt, run)` says every frame where things are:

- `S.put(T, p, o)`, `S.hang(T, ring, o)`, `S.carry(T, world, quat, o)`, `S.sling(...)` hold a piece of cargo; `S.at(T, joint)` is where one of its joints is now,
  `S.pull(T, 'L', p)` brings a hand to a point. Claws are sent to joints, not to where joints are expected to be.
- `Arm.by(x, y, z, seconds, tag)` is there in exactly so long; `Arm.to` follows. `run.cue.k(t, a, b)`, `.bump(...)`, `.t('beat')` are the clock.
- Whatever `S.put` is told, `Cargo.to` moves the body there smoothly, and knows when it was asked for something impossible: `jumps` is what
  `tests/test_plant_motion.py` counts, over every run of every machine, at sixty frames a second.

## Too many

There are benches for so many and no more. Whoever the Arbiter has no bench for, and whatever the yard at the back has too much of (`Plant.overflow`: out of a
hole in the wall under the roof, every half minute or so), goes along one rail to **the Drop**: a hook that opens over a hole in the deck, with the Compactor's
mouth under it. It waits for the box to be empty; until then whoever is on it can see in. Some fall at once, some are let hang while it clicks; some have hold of it when
it opens, and are shaken off. One in three loses something to the rim, and that is pressed with them. What comes out is a cube, and is still who it was
(`form() == "cube"`: it can be carried, stacked, bought, talked to). Nobody goes round and round.

A works from before there was a Drop has the hatch cut in its deck when its chunk is next loaded, once, and only out of its own plates (`Plants.hatch`); whoever was
on the old loop is put on the new rail when the save is read. What a player lays across the hatch goes down it with the next one.

## The light in there

The building has light in its air and nothing that gives it (`PLANT_LIGHT`); the browser hangs what gives it (`hall.js`): a dish on a cable over every machine that somebody
is worked on at, a caged lamp under every deck. Some burn, some are dying, some are dead, and a few are heads, which turn to whoever walks under them. In the hall
the light of the air counts for little and the day comes through glass nobody ever cleans (`DIRT`), so it is dark between one lamp and the next.

- **The map.** Once the hall's chunks are there it is looked over from above, a few columns a frame and round and round, for what light stops at (a deck, a machine; not a
  grating). From that comes a texture, two points to a block: how much falls on what is highest there, how high that is, what the caged lamps give below it. The blocks look
  it up in their own shader (`world.js` `uHallMap`), so a deck throws a shadow, and so does a floor a player puts in. `Hall.at(x, y, z)` tells machines, cargo, people and the
  player's own hand: whoever is carried out from under a lamp goes dark.
- **Fire.** The three hottest things near the eye light blocks (`uFire`) and everything android (`uHot`), and hang in the dirty air between (`uMist`: the light of a point
  scattered along the way from the eye to whatever it looks at), so what stands before the pot stands out black against it.
- **Stopped.** The lamps go out one after the other, from the mains on; then every third comes back red, on blocks and bodies alike, until somebody starts it again. What metal
  was on its way down comes down.

## What a player can do

E, or the right button, on anything in there: a machine opens its window, a red button is pressed, a belt gives up what lies where one points (it has its name under the
crosshair), somebody on a hook can be spoken to.


Hand somebody in at the counter (whoever is awake is asked about twice), get a numbered stub, ask where they are now, pay to have them back while there is
somebody to have back. Buy limbs, heads, metal, cubes, whole second-hand ones, and what was in people's pockets. Press a red button: everything stands,
until the staff find out who it was. Get somebody down from a hook while it stands. Break a belt: it ends there, and somebody comes to mend it. Stop one machine, or say what
becomes of the good, the poor and the heads, from the board in the control room. Put something into a machine, or somebody. Ride a belt. Fall in.

## How they move

`web/js/android/mimes.js` is a library of a hundred-odd movements, each a function `(P, t, q)` that says where a body's joints should be: 82 things androids are **made for**
(`JOBS`: to conduct traffic, to lay bricks, to fold, to sing, to salute), 28 one does **on a hook**, 9 **on one's back**. `OWN[class][model]` says of each of the 120
models what it was made for, what it does more of than its class, and how quick it is. `Act` (act.js) chooses, by that, by how afraid they are, by how near the next machine
is, who is watching, what was just heard; and moves the joints as springs do, each class with its own weight, stops and tremble (`BUILD`), a Basic
from one stop to the next. A body swings from its hook as what carries it goes, and as its own weight shifts.

- A head by itself (`Nod`, `web/js/android/nod.js`) has what a neck can do of all that; it watches whoever is near, and what is ahead more. Some are strapped with their eyes bound:
  those listen. Some with their mouths.
- In front of the pot, the teeth or the box there is `doom.js`: five stages - it is seen, it is near, it has them, there is half of them, there is a hand - and each class its own
  ways through them. Three in ten go on with what they were made for.
- On their own feet, in the street, the same movements are their idling, and every model walks its own version of its class's walk (`moves.js`: `STEP`).

To add a movement: a function in `JOBS`, `HUNG` or `LAIN`, and its name in somebody's `OWN`. `tests/test_plant_motion.py folk` checks that no two models of a class
spend their time alike.

## Looking at it

    python3 tools/plant_clips.py clips.json 1500 7                 a plant at work, recorded: one of every way every machine has
    node tools/plant_gallery.mjs --clips clips.json --k unmaker    a contact strip of one   (--eye x,y,z,x,y,z: from where, at what)
    python3 tests/test_plant_motion.py meter unmaker,drop          what jumps, by machine and run
    python3 tests/test_plant.py                                    the building, the line, the drop, the people
    python3 tests/test_plant_hall.py                               its light, and what answers to a hand
