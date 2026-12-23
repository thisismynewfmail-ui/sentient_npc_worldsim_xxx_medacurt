# needs.md: d4-spinneret

## For everyone
(nothing yet)

## For the owner of `sentient/hollow/hive2/deck2.py` (layout)
**The Mill Gallery's facing row never gets a spinneret.** Read in f43b66c, not run: `spots = ((80,13),(80,16),(80,19),(80,22),(85,14),(85,17))[:cap]` lists the four places of the x 80 row first and `cap("spinneret")` is 2 / 4 / 4
(small / medium / large), so no generated hive ever places one at x 85. The kind's concept (selection.md: "the facing rows are the hive's best place to plan an escape, and the plan spreads") and its social channel "facing" (rate x2) then
have nobody to face.
Reproduction: build a medium hive of any seed, list the devices of kind `spinneret`: every x is 80 (relative to the plan's origin).
Proposed fix: interleave the list - `((80,13),(85,14),(80,16),(85,17),(80,19),(80,22))[:cap]` - so a hive of four has two pairs across the aisle. The row's social range must then be 5.5 (the pairs stand 5.10 and 5.39 m apart).
Until then the kind works with same-side neighbours 3 m apart (range 4).
