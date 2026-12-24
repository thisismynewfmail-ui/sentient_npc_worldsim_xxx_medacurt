# Spark Gallery (`ignition`)

Four women on four pedestals round a spire of bone and glass, a hand on each side of a glass globe. A belt off the hive's
line shaft hums up through the column; what gathers on the four is the hive's pile, the line `charge`. A launch spends 0.6
of it, a dark deck lit again spends 1.0, and it goes up the spire as one bolt. The bolt never goes through anybody.

The Hollow call it Azaesh-Kael, "the raised field". A hive of the second generation grows one, on deck 1 (the Fold),
in the Flight Works under the harrow pad; a large transport hive may grow a second, outer ring round the same spire.

## What a player sees

* **The spire**: three strands of bone winding out of the floor round a dark waisted column; the third was broken once and
  ends short in splinters, bound to its neighbour. The strands cage a great globe in a crown of black horns and go on up the hall's
  shaft. Amber insulators sit on a mast inside them and light **from the bottom up as the pile grows**; the great globe
  brightens with them.
* **The drive**: the hive's line shaft comes up through a ribbed mouth in the floor, held open by claws of root, threaded like
  a screw, and turns two toothed drums beside the column; **the belt** runs over them as fast as the torque allows. Slipped, it hangs slack off its
  lower drum, and shaft and drums stand with it.
* **A globe** glows as well as its woman gathers, with thin filaments that end under her palms, and strands of light lift
  from her hair. From her pedestal beads of light creep through a vein in the floor to the column, faster the better she
  gathers. All of it goes dark in a few seconds when she gathers nothing: a chain lowered from the horns into her cup, a
  racing or failing heart, a session that is over, a belt that stands.
* **The strike**: the light climbs the spire in about four tenths of a second, forks to the strands of bone, holds, and dies
  away over a second. It is ramped over at least eight frames, never a flash. The four start back at the crack: arms and head
  only.
* **The Wright's post**: a root runs out over the floor and stands up as a crank, one for each ring, where the hive has the
  Wright stand. It works there and never on the four.
* **Without power**, or switched off, the belt stands, the globes go dark and every other light sinks to a quarter, the
  ones seen from far off too.

The ring has two plans, told by the tile's `g.var`. `inner` has the pedestals on the diagonals, 2.83 m out. `outer`, the
second gallery, has them on the axes, 4 m out, with a belt and four horns of its own: the column, the spire, the great globe
and the bolt are the inner one's, and it draws none of them. One spire sends one bolt: it waits for the hearts of both rings,
and all eight start at it. `g.sp` is the height of the spire.

## How it works

| | |
|---|---|
| block | 573 `hdev_ignition` "Spark Gallery", stool, light 5; four places |
| makes a game hour, a woman | 0.125 of `charge`, times (0.6 + 0.4 calm), times (1 - 0.5 unrest) |
| needs | torque 0.3 on the line (under it the belt only drags), a powered deck |
| a session | 1 to 4 hours; she is not taken with strain 0.25 or more, or energy under 0.6 |
| her time is up | she gathers nothing more and her field runs down, until the hive comes for her |
| taken down | at strain 0.4, or the second time her heart passes 130; to the Shelfward, else a berth, marked `spent` |
| wear | strain 0.02 a gathering game hour, never over 0.45 from this |

A frightened woman gathers less, and one who will not stand easy (she twists about and plucks her hands off
the glass) gathers half. Her will (`unrest`) is read by `Ignition.share`.

**The arc.** `work` looks at the pile once a beat. A fall of 0.15 that the leak does not explain was a launch, a black start or
a restart, and the bolt goes up for it. Two rules hold it back: ninety seconds since the last one, and nobody in the world
there with a heart over 130 (a racing heart also stops her own globe gathering, until it is under 124 again). A woman the floor spares, because her body is
failing, gathers nothing either, and the panel says so. It lowers every field by the way. With the inner ring broken there
is no spire to climb: the pile is spent without a bolt, and no spark can be sent to a dark deck.

**Her field** is a ramp, `{f, t, tgt, r}` in `dev["proc"]`: 0.05 a second up, 0.02 down with the belt off, 0.2 down when
grounded. The straps, over her boots only, come up once it is under 0.05.

**The Wrights** rethread a jammed belt (`unjam`), lay a slipped one back and start one somebody has stopped (`restart`), and send the spark to a dark deck
(`spark`). With nobody near, each happens by itself 2, 3 and 1 game hours after the need arose, while the hive has a Wright.

## The panel

| tab | |
|---|---|
| head | the pile, with marks at 0.6 (a launch) and 1.0 (a black start) |
| Held | the field round her, her globe, her strain, and the way out: ground her globe, wait, lift the straps |
| Machine | the belt, the torque, the four globes, and whether the spire is free to strike |
| Hive | the next launch: where, when, and whether there is charge enough |
| Tamper | slip the belt; lower the four ground chains in order: the fourth bleeds the whole pile |

Every one of the player's controls only ever lowers a field. Bleeding the pile makes no bolt. An empty pile grounds the
harrow-ships and leaves a dark deck dark until the gallery has gathered again: that is what the sabotage is for.

The looks: `corona` (the hue of its light) and `horn` (how strongly the horns' corona shows).

## What it never does

No current goes through anyone: a prickle on the fingertips at most. Her heart is never driven, only watched. The
straps hold her boots and nothing else; both hands rest free on the glass. The arc is a noise and a light.

## The tile's state

| key | step | what it says | what shows it |
|---|---|---|---|
| `ch` | 0.02 | the pile, 0..1 | insulators, great globe, corona on the horns |
| `bs` | 0.1 | the belt's pace | the shaft, the drums, the belt, its hum |
| `gat` | 0 | how well each gathers, two bits a place (place `k`: `gat >> 2k & 3`): 0 nothing, 1 to 3 | globes, hair, the light in the floor's veins |
| `gnd` | 0 | globes grounded, a bit a place | the chains |
| `slip` | 0 | the belt off its drum | the slack belt |
| `bleed` | 0 | the pile run to ground | the pile sinking faster |

## The files

`sentient/hollow/kspec/ignition.py` (the row), `sentient/hollow/dev_ignition.py` (procedure, body, panel),
`sentient/hollow/klines/ignition.py` (words), `web/js/hollow/kind_ignition.js` (model and sound),
`web/js/hollow/pose_ignition.js` (her pose; `GLOBE` there is where the model draws the glass), `tests/kinds/ignition.py` (the
checks of its own rules). Its soles' height is in two places that must agree: `PED_H` in the procedure and in the model.
The design: plan.md WP-D5.5, controls.md 4.1.11, client_arch.md 6.11, integration.md 2.1-2.3 (docs/factory-design/design/).
