# d5-censer: faults and gaps outside my seven files (found by reading; none reproduced in a run)

## For everyone
- Measure your real spot before you design the body: hive2/spots.py wins over layout.md, and heights differ a lot between
  halls (the galleries have 9 m clear, the deep pens 4 m). columns.py in this folder prints the free cells round every
  placed Censer. For another kind change the name in lines 15-16 and, if it has no `hang`, take a cell over its anchor `a`
  in line 19 (I have only run it for the Censer; run it from a worktree root, about 90 s).
- A slotless fixture that makes or eats something only now and then must define Kind.eco_units, or it does so all day.

## 1. web/js/hollow/fx.js:598 (hollow_haze)
`case 'hollow_haze': call('hollowExhale')` plays the exhale for every message, also `on: 0` (the haze's end), so the
Censer would breathe out loud when its haze is already gone. Proposed: only when `m.on` is not 0. Until then: send the end
of a breath only through st.hz and no `on: 0` message (then docs and CONTROLS' "at start and end" need that word).

## 2. web/js/hollow/devices.js (beacons 2451, pick 2199): fixed per kind
A body that hangs at tile.g cannot have its beacon or its pick box there: both are constants of the kind. For the Censer
that is 4 to 8 m to the side and 6 m up, different in each hall. Proposed: a beacon or pick entry may be a function of
dev, read once when the device is made. Until then: beacon and pick on the console only.

## 3. design/layout.md, the deep pens' censer
It says z 37; hive2/spots.py:200 has z 33. The document is out of date (for the closer).
