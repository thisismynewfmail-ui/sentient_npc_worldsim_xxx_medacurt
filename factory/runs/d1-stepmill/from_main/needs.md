# needs.md - d1-stepmill (first builder; found by READING, no reproduction was run)

## For everyone
- Crowned kinds (stepmill, galley): the framework takes the crown off only for freed / rescued / bound (sentient/hollow/devices.py:235 CROWN_OFF_WITH,
  used at 2415 and 2465) and on a move to an uncrowned kind. "floor", "power", "gone", "admin" are not in the table: a crowned woman let go by the vital
  floor would keep her crown. Until the table grows, each crowned kind's on_free does it (holds.crown_off / crown_off_record, both quiet).
  Proposed fix (devices.py owner): add "floor", "power", "gone", "admin" -> "released" to CROWN_OFF_WITH. Not reproduced yet: prove it with bed.let_out(her, "floor").
- Any kind placed facing WEST or EAST with `sc` cells: the client design's local axes are not the placed ones. Work out local axes from
  devices.js `_place` and your hall's deck file before you draw.

## For the coordinator / halls package
- F/runs/halls/brief.md has no identity row for the Mill Hall (deck 3, box 36..47 x 12..24).

## For the client design's owner (documentation only)
- client_arch.md 5.3 `stepmill`: lean .12 has the wrong sign for the code (o.lean > 0 leans back; devkit 06_look.md 1.2). 6.24's frame has the drum along
  local x, the generator lays it along local z.
