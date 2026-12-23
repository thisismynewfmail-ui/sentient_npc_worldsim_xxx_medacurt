# d2-arbour: what I need from files I do not own

## For everyone
- `KIND.origin` must equal the centroid of the kind's seats: the server places the tile by it (`g.ax`). A model drawn round another origin sits beside its own places.
- A long skirt is a wall: nothing closes round a shin under it. The arbour's cage lies flat on the cloth instead (kind_arbour.js `cloth()`: reads the skirt's last ring).
- `uI` of a mesh above about 4 breaks the light rule when a machine breaks: the framework takes a share of it a frame.

## Open (as of factory-next d219a82a)
1. **A break mended out of the world** waits in `med.inj` at 0.8 and a dressed limb in `med.bound`. A woman loaded anywhere but in an arbour still shows the break until wp28's section 5 (`devices.bones`) is merged. That is all `med.inj` needs. `med.bound` (list of limb parts) is read by the arbour alone: `devices.bones` could take it down the same way (`dressed` True, `bleed` x 0.2, strike the key).
2. `Arbour._call` asks for the injured and seats a healer, hourly. When wp28 section 5 is in, its patient half serves only a woman who lies in a cradle because the board was full.
3. No gate per place: the row's `entry` holds for patient and healer alike, so the Cantor may put a woman without any craft at the healer's step. She teaches nothing (`Arbour.teach`); a gate should ask `skill.medicine >= 0.35` for place 1.
4. `logistics.collect` empties a supply tray (dressings, splints) as if it were goods made.
5. `study.medicine` never fades (plan: 0.02 a day): no code does it.
6. `panel_math` clamps the arbour's cage input to 0.5 and up.
7. `tests/test_hollow_controls_fuzz.py` S4 calls `ECO._fail`, which economy.py does not have (if still red).

## Closed since the first round
nopreg / the doors, `recovery_for` by generation, dump_kindspec, the registry's stub rule, N-5b, minds2 and captive_mind with live kinds, chores' named points, the runner's REACH["U-W"].
