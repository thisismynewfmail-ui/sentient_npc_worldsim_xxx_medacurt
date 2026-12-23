# Endless Stair (`stepmill`)

Status: live (WP-D1.4). The Hollow call it Voira-Esk, "the climb without end".

## What it is

A long drum of paddle-steps half sunk in its pit. Six crowned women stand in six ribbed stalls and climb it; the steps
come down to meet their feet, so they never rise. Partitions hide them from each other: they hear each other's feet. The
drum's axle drives the hive's line shaft, and every belt in the hive hangs on that shaft.

* **Place:** deck 3, the Mill Hall; one drum, two in medium and large hives (the second four metres off, facing the same way).
* **Places and pose:** 6, `stepmill`: climbing in place, a hand in each of two soft loops on the rail.
* **Tended by:** the Wrights (`unjam`, `restart`: the hive's work, never the player's).

## One rule

    climb = running x power x drag dial x (1 - 0.6 resist)      (0 in a stall that stands still)

`Stepmill.climb` is the only place it is written. From it come:

| what | how |
|---|---|
| torque, waste heat | `eco_units`: the sum over the climbers of tone x crown grip x climb; 0.15 and 0.04 a game hour each |
| her body | `ahead`, a closed form: strain +0.07 x climb (cap 0.6), energy -0.06 x climb a game hour; her feet ache 0.1 + 0.4 strain |
| the drum's speed `st.w` | eases to 0.9 rad/s x the climbers' mean climb (3 s; 0.7 s when jammed: it brakes, nobody is thrown) |
| what the browser shows | her segment and her gait run at 0.25 m/s x climb; the wheels and the shaft at `st.w` |

`tick` (in the world), `bg` (out of it) and `exposure` (what the panel's monitor weighs) all call `ahead`, so an hour in one
step equals an hour in seconds. Out of the world her `resist` is the constant 0.15.

## Her stall stops

* by a hand (`stopstall`, or the emergency stop): it stands until the hive starts it again (`restart`, no sooner than half a game
  hour later, and only under a woman who still wears her crown);
* by exhaustion: under energy 0.08 the step stops under her and she hangs on the rail; at 0.35 the crown drives her on;
* with the whole drum, when it is wedged or without power.

Her shift ends at strain 0.6 or energy 0.12 (then the Somnarium), and after 8 game hours at most. Nothing here ever makes it longer.

## The panel

* **Release:** stop her stall, prise the crown off (it comes away inert, yours), help her down. On a wedged drum every stall
  counts as stopped, so the way out is open at once.
* **Care:** stop her stall, salve her feet, set the rail true (15 % less strain for all six at best), speak, tap the rail.
* **Drag on the drum:** down only, to 0.4: slower for all six.
* **Sabotage:** wedge the drum; lift the gear box cover, let the grease run out, unship the shaft (no torque for three game hours); the
  stall cams; the stall bolts (nobody new for two game hours).
* **Looks:** `drum` (the light behind the steps' lips), `rail` (the inlay of the rail), `clunk` (how loud the paddles are for you).

## Her mind

Seven ways of bearing it: climb, count, resist, whisper, stumble, slump, despair. She whispers only when somebody climbs past
one of her partitions. If she resists hard the crown pulses, at most once in 8 s; it frightens, it does not wound. Two women climbing side by side
without fighting it fall into step, and both remember it kindly.

## The model (`kind_stepmill.js`)

A hero kind with its own far form: at most 12 draw calls and 30 000 triangles near, 4 far. The file has two frames: the row's (x along
the row, z = 0 under their feet, -z to the drum) and the device's (the anchor's cell, facing down the axle); `M_ROW` turns the
one into the other. The places are the layout's (`hive2/deck3.py`), not the frame CLIENT 6.24 sketches.

* The drum (`DRUM` in `pose_stepmill.js`): its axle 0.7 m under the floor, its lips on a radius of 1.74 m, 68 steps 0.161 m apart along it
  (`STEP_M` in `dev_stepmill.py` counts by it), each 0.14 m higher than the last. Only the arc over the floor is made; a segment
  turns by less than one step and starts again.
* Her feet stand on those very steps: `hx` tells the pose how far the step under her has sunk (`ph`), and the pose sets the bearing foot on
  it and carries the other over the next lip, for every length of leg. Switched off or without power the drum comes to rest and its
  lights go down.
* A second drum (`var` 1) has its stand on the far side; `layoutOf` gives the Wright a point there.
* The drum's ring, the idler and the shaft's wheel have one pitch of tooth. A wedge of bone sits between them while `jam` is set.
* The rail and its loops are drawn from `RAIL` in `pose_stepmill.js`, so a hand and its loop never part.

## The row

| | |
|---|---|
| block | 508 `hdev_stepmill` "Endless Stair", cube, light 4 |
| decks, halls | 3: `mill_hall` |
| tier | A |
| places | 6, pose `stepmill`, crowned |
| power | 0.005 a place at work, let go fourth when a deck runs short |
| makes a game hour | torque 0.15, heat 0.04 a climber |
| uses a game hour | nothing; the crown she wears is lent |
| wanted most by | the labor doctrine |

The tile's state (`tile.st`), each key with the least change worth a push (0: any change):

| key | step | what it says |
|---|---|---|
| `w` | 0.05 | the drum's speed (rad/s) |
| `jam` | 0 | the drum is wedged |
| `stall` | 0 | stalls that stand still (6 bits) |
| `n` | 0 | climbers, 0..6 |

Its files: `sentient/hollow/kspec/stepmill.py`, `sentient/hollow/dev_stepmill.py`, `sentient/hollow/klines/stepmill.py`,
`web/js/hollow/kind_stepmill.js`, `web/js/hollow/pose_stepmill.js`, `tests/kinds/stepmill.py`. The design: plan.md
WP-D1.4, controls.md 4.3.2, client_arch.md 6.24, integration.md 2.1-2.3 (docs/factory-design/design/).
