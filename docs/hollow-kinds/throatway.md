# Throatway Station (`throatway`)

The Hollow call it Kheissa-Tesh, "the swallowing ways".

## What it is

A dock on the tubes that join the hive's decks. A blunt car of black chitin stands on two rails with its tail in an iris of
bone, held by a cage of ribs. A clothed captive sits upright in it, knees up, hands on her knees. The hatch slides shut, the
tube swallows the car, and she is on another deck. The car is opaque: she learns no way out by looking.

Nothing is moved by the clock alone. She goes where the Cantor's order for her says, and only when somebody waits there.

## Where and how

* **Place:** every deck. Its stations are the layout's: the gate, the Fold, the landings of the Spine, and the wings' heads.
* **Place and pose:** 1, `throatway`: seated, both soles on the floor of the car. She faces the nose.
* **The model:** the ring and its wreath of vertebrae, nine blades, a gullet that turns down into the floor, the cage, a pillar on
  her left with the switchboard and three valve wheels, and a brow with three signs. Where a wall stands on that side
  (the Blood hub) the whole station is mirrored.

## Her ride

| phase | how long | what happens |
|---|---|---|
| `board` | 8 s | the hatch closes, at x (1 - 0.8 x her `wedge`): a foot in it holds it back |
| `seal` | 3 s | the seals take |
| `wait` | until it may go, at most 60 s | the panel names the one thing that holds it |
| `fly` | 5-20 s, by the way | her hold is the far station's from the launch; the browser draws the car in the tubes |
| `docked` | at most 60 s | shut, until a Keeper opens it |
| `eq` | 5 s | the hall's air is let in |
| `open` | 8-24 s, more if she is sick or afraid | she climbs out by herself if nobody takes her on |

(Clock seconds. The 60 become 100 while a Keeper stands within 4 m.)

**It is not launched** without an order to another deck, with the station stopped or the iris locked, with the pressure under
0.3, while her nausea is over 0.5, with the far cradle taken, or before a Keeper of the far deck is promised to her
(`chores.reserve_keeper`; in a tree without it the station keeps the promise itself). A woman already on the right
deck is let out at once. Out of the world nobody is launched.

**The pressure goes** while she rides: the car rolls to the nearest bare station, takes in air and opens by itself.

**After 60 s with nobody there** it opens and she steps out dizzy. Her order is kept, and no alarm is raised.

## What a trip costs

0.02 pneuma, 0.001 sap and a fortieth of a chitin plate, all taken at the launch. The row's plate is 0 by the hour, because
the settle draws nothing for it. With no plate in the vaults the iris wears: after eight such trips it jams. It uses 0.002
power at rest.

A jolt at the launch (0.10) and one at the docking (0.12 x the dial `soft`) are all it does to her: nausea, never past 0.35.

## What she does

`curl`, `count`, `wedge`, `call`, `panic`, `despair`. Two of them reach the machine:

* **wedge:** a foot in the hatch, only worth it while the hatch still moves.
* **count:** the car's record keeps the seconds she counted. That share is her chance to learn the way (0.08 a trip at a full
  count), and she gathers herself in as little as half the time once it opens.

## The player's hands

| verb | class | what it does |
|---|---|---|
| `equalise`, then `free` | release | lets the air in, then opens the hatch |
| `reroute` | release | turns a car in the tubes to this station or to the gate, and frees her there |
| `vent` | sabotage | the pressure to 0: every car stops at the nearest station and opens |
| `wheels` | sabotage | the three wheels in the order of the brow's signs: no launch for two game hours |
| `goods` | loot | a crate off the ledge, out of the hive's own goods |
| `air`, `speak`, `tap` | care | less sick; heard through the hull |

The dial `soft` only softens the docking. `unjam` and `restart` are the hive's own.

`vent` is CONTROLS' "bleed the valve": `bleed` is one of the framework's harm words, and a verb of that name is refused to the
player. The tile's key is still `bleed`.

## Who tends it

| chore | caste | when |
|---|---|---|
| `meet` | Keeper | a car has docked and is shut |
| `free_capsule` | Wright | a car that cannot leave |
| `unjam` | Wright | the iris jammed |
| `goods` | Drone | crates wait at a landing and the pressure cannot carry them |
| `restart` | Wright | the station was stopped |

They work at the hull's nose and the hatch's rail, before the machine, never on her.

## The tile (`tile.st`)

| key | step | what it says |
|---|---|---|
| `dock` | 0 | 0 no car or a bare one, 1 shut, 2 open |
| `ir` | 0.25 | how far the iris stands open |
| `pn` | 0.1 | the pressure: the light in the ring's groove |
| `lock` | 0 | the iris is locked |
| `bleed` | 0 | the line was vented within the last game hour |
| `who` | 0 | 0 nobody, 1 a captive, 2 goods |
| `clue` | 0 | `{"wheels": [a, b, c]}`, the order of the wheels, as the panel's lock makes it |

`dock` 0 with `who` 1 is a car on its way here; the iris draws wide (`ir` 1) for its last three seconds.

## What it never does

No launch unsealed. No window, no light from inside, nothing that splits or closes round her but one sliding hatch. No
person under eighteen, ever. No reroute into a device: every way the player can turn a car is a way out.

Its files: `sentient/hollow/kspec/throatway.py`, `sentient/hollow/dev_throatway.py`, `sentient/hollow/klines/throatway.py`,
`web/js/hollow/kind_throatway.js`, `web/js/hollow/pose_throatway.js`, `tests/kinds/throatway.py`. Its tests: `python3 -B
tests/test_hollow_kind.py --kind throatway`. The design: plan.md WP-D1.6, controls.md 4.3.9, client_arch.md 6.31.
