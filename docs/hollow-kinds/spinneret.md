# Clot Spinneret (`spinneret`)

Status: built and live, wave D4 (WP-D4.2).

The Hollow call it Thyssa-Kael, "the binding thread".

## What it is

Two great spindles whirl in a frame of bone, spinning a thread of clot-silk out of her blood; what they do not need goes
back to her. Wrights mend the hive's machines and walls with it.

Every repair the factory makes costs silk. A tall frame of bone like a spinning wheel: two great chitin spindles whirl
with flyers orbiting at the spars' ends while her platelet-rich plasma, set by a dripping gland's broth of ichor, is
spun into pink-gold fibrin thread that visibly tightens as it sets - clot-silk. Wrights spend it on faulted and broken
devices, breached walls and torn tubes; the Arbour dresses wounds with it. The whirr covers low voices: the facing rows
are the hive's best place to plan an escape, and the plan spreads.

## Where and how

* **Place:** deck 2 (the Sanguine Works): the Mill Gallery off the Sanguine Hall: two facing rows of four to six under a
  low ribbed arch.
* **It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive gives
  itself a new machine.
* **Places and pose:** 1, standing (back to a curved resin board, arms low and a little out on bone spars, lines in the
  inner elbows).
* **Tended by:** Wrights (its users: re-thread, regrow, take bobbins), Drones (bobbins to the Wrights' rack), Keepers.

## What it never does

Draw-and-return; a 200 ml circuit rinsed back on any stop; it stops at a platelet floor so her own clotting stays safe,
at any open bleed, at blood loss 0.1 or consciousness 0.7.

## How it works

**The machine.** One spine of vertebrae stands off to her right and carries a great leaning wheel of claw-shaped rim
pieces and ten spokes: one is lost, one is splinted, and torn silk hangs between three pairs. A neck of the same vertebrae bends over
the back-board into a comb of eight teeth, two of them turning spindles and six the pegs of the rack; the comb ends in
the gland, five bone claws round a dark core with short rungs of light. Under it, at her left, a trough of split bone
catches what drips. The thread runs trough, guide hook, spindles. A crank on the wheel drives a rod down to an armoured
mass by her right foot. The cell before her is always free: that is where a Wright or a visitor stands.

**The draw.** Two lines at the inner elbows lend 200 ml of her blood to the lines and the trough within a minute. The
platelets are kept, everything else comes back, colder. What an hour of it does, at the hive's full pace:

| | |
|---|---|
| her platelet deficit (`med.plt`) | +0.08 an hour; it stops at 0.35 (195 of 300) and asks nothing again until she is back under 0.30 |
| silk | 0.667 of a bobbin (one in an hour and a half) for 13.3 ml of ichor |
| the circuit | 200 ml lent, never spent: back in her within 15 s of any stop |

The numbers of a stretch of time are worked out in one closed form (`Spinneret.course`), so an hour in one step, an hour
in 1200 steps, and an hour out of the world on her index record all agree. Pace is the draw clamp times the power
factor; the silk also follows the ichor in reach.

**It stops by itself** at the platelet floor, at an open wound, at blood loss 0.1, at consciousness 0.7, in a dark deck,
when her session is over or her body is failing. A Wright's hand is needed only after a stop somebody made.

**Her will is in the thread.** A woman who jerks the lines makes the silk snarl: up to 40 % less of it, and the strand
hangs slack where anyone can see it (`ten`). It costs her nothing extra in blood. Women who stand it out feed the hive;
women who fight it make it repair slower.

**Her mind.** What she does is weighed from what she is and what is near: watching the thread (curious women, while it turns), jerking the
lines, talking low to the woman at the next wheel (the whirr covers it, less so with one of them close by), light-headedness as
her platelets fall, despair. She notices a full bobbin, a chill as blood comes back, and the quiet when it stops.

## What a player can do

Only easing, freeing, taking and sabotage: nothing on the panel makes it draw harder.

* **For her:** lower the spars (her arms rest), turn the draw clamp down (0.3 to 1; her stay does not grow), brake the
  spindles (the strand in the air is lost, a tenth of a bobbin at most).
* **Free her:** rinse and return, withdraw the lines, release the spars. Or spring the spars at once (the override):
  the circuit still goes back into her.
* **Take the bobbins** from the rack; the hive is short of them.
* **Snarl the spool:** the bobbin and the rack are ruined, and nothing is drawn until a Wright threads it again.
* **Seal the gland:** a scute on the comb's shoulder lights three glyphs in turn; throw the toggles in that order. A
  wrong order only gels the trough. A sealed gland costs the hive one bloom to regrow, and then has a new order.

## What the hive does

Wrights thread, regrow and restart it at the trough, the wheel's rocker and the gland; Drones and Wrights take the
bobbins from the end of the rack. Their hands work on the machine, never on her. With nobody near, a restart is done
after three game hours, a repair or a collection after two, and only if a unit of the right caste lives. Silk mends the hive's faulted
machines, so a hive short of silk stays broken longer.

## The row

| | |
|---|---|
| block | 498 `hdev_spinneret` "Clot Spinneret", carpet, light 4 |
| decks, halls | 2: `mill_gallery`, `sanguine` |
| tier | A |
| places | 1, pose `spinneret` |
| release | "Release the spars" |
| power | 0.01 a place at work, let go third when a deck runs short |
| makes a game hour | clotsilk 0.667 |
| uses a game hour | ichor 13.3 |
| holds | adds room for clotsilk 8; a tray of clotsilk 6 |
| wanted most by | the harvest doctrine |

How the rates are read: a bobbin takes 20 ml of ichor.

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `sp` | 0.1 | the spindles' speed, 0..1 |
| `bob` | 0.05 | the bobbin, 0..1 |
| `drip` | 0.1 | the gland, 0..1 |
| `ten` | 0.1 | the thread's tension, 0..1 |
| `seal` | 0 | the gland sealed |
| `snarl` | 0 | the spool snarled |
| `rk` | 0 | bobbins in the rack, 0..6 |
| `rest` | 0 | the spars lowered |
| `clue` | 0 | the gland's order |

The look (`cfg`): `sheen`, the thread's colour; `gland`, how bright the rungs are.

Its files: `sentient/hollow/kspec/spinneret.py`, `sentient/hollow/dev_spinneret.py`,
`sentient/hollow/klines/spinneret.py`, `web/js/hollow/kind_spinneret.js`, `web/js/hollow/pose_spinneret.js`,
`tests/kinds/spinneret.py`. The design: plan.md WP-D4.2, controls.md 4.2.2, client_arch.md 6.14, integration.md 2.1-2.3
(docs/factory-design/design/).

Its checks: `python3 -B tests/test_hollow_kind.py --kind spinneret`. The pictures:
`node tools/hollow_devices_gallery.mjs --kinds spinneret` and `node tools/hollow_people_gallery.mjs --only holds,standins`.
