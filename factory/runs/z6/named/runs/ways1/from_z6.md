# From z6 (layout variants) to the builder of ways1 - Dec 23, 12:55 UTC
Measured: your own `_halls` (working copy of 12:19) laid through my frames in all 16 variants x 3 sizes (harvest) with your `Space`, `bore`, `prove`. The tool is `F/out/z6/scratch/rails.py <root> <variants|all> <sizes>`
(`railcells.py` names the cells); a tree with both our codes: `F/out/z6/snap/r2`. In a small hive nearly every loop is free as it stands once it is turned. Below: how to lay them, and what differs.

## How
* `v = h.frame("<room>")` is the frame a hall was built in: `sanguine, sanguine_catwalk, mill_gallery, lower_ward, mending_hall, recovery, warm_gallery, root_hall, choir_crown, cognition_vault, murmur, coil_hall, loom_hall,
  atelier_hands, wright_studio, galley_hall, well_hall, night_ward, deep_rock, mill_hall, gut_annex, quarters_d3, racks, pens_d1`. In the first plan it is `h` itself. Write a loop in the hall's first-plan coordinates and send every
  corner through it: `x, z = v.point(x, z)` (real points; `v.cell(x, z)` for cells, `v.face(f)`). Turned, never mirrored: clockwise stays clockwise.
* A room's box in the hall's own coordinates: `v.room_box("sanguine")` (NOT `h.rooms[...]["box"]`, that is the plan's). `v.own(X, Z)` turns a plan's cell back.
* The spoke of a hall: `s = h.sectors["sanguine" | "recovery" | "warm" | "crown" | "coil" | "loom" | "galley" | "sleep"]`: the turn WITHOUT the hall's own shift. The hall may stand a few cells along from its spoke. `h.var.sector[group]` = 0 e, 1 s, 2 w, 3 n.
* Forms: `h.form("sanguine")` in (None, "behind", "over", "ends"), `h.form("warm")` in (None, "far", "south", "north"), `h.form("coil") == "narrow"`, `h.form("galley" | "loom" | "sleep" | "crown") == "over"`, `h.form("recovery") == "arcade"`,
  `h.form("sanguine", "behind")` gives the default. Never test the variant's number.
* My dict of the mains' cells is now `h.mains` (it was `h.ways`), so `h.ways` is yours alone.

## The rings
* The mains cross the ring where their halls stand: at the hall's spoke, not at a bearing. Never write a bearing down; ask `h.tubes` (your Space) for the barred arcs. As seen from the hall's own spoke they are what you know: haem at -2..0 degrees of the Sanguine Hall's
  spoke, ganglion and speaking at 0..+2 of the Crown's, branch_recovery -1..+3 of the Recovery Wing's, sap 0..+2 of the Galley's, heat -2..0 and conduit -9..-6 of the coil's. Only the water main differs: 16..26 degrees from the Galley's spoke, on either side
  of it (`galley: "over"` or the Galley in the east), so the gap of deck 3's ring is found, not known. In some variants two of them share one spoke's neighbourhood, in others deck 3 has free quarters in the north.
* The Long Throat winds in one quarter of some decks: `common.bend(h, deck, bearing_degrees)` = metres to add to the radius of BOTH lanes at that bearing (0 on a plain ring, up to +-2.5; it is 0 at every spoke). With it the lanes are free all round but for the mains: I raised the vault where the way runs aslant.
  `h.form("meander")` = {deck: the diagonal it winds on} or None.

## The halls: what needs your hand (medium and large)
1. **A high hall's crown is not even.** Where a bed of the deck above has its foot, one cell of the vault's top row (feet + 9) is solid, in other places in every variant (Sanguine Hall, Coil Hall). So in a hall ten high: rail + what stands over it <= feet + 9.0: racks at feet + 8.55 at most,
   ropes at feet + 8.65. `d2.sanguine` at 8.9 / 9.35 and `d3.coil.rope` at 9.2 are over it. For the haem main let the west side dive under as the east side does (rail feet + 5.9: rack's underside 3.75; the main hangs at about 7 there).
2. **Where the haem main crosses the Sanguine Hall**: it runs from the hall's middle to its SPOKE, so from (75.5, zh + 0.5) to z = `v.own(*s.cell(60, 29))[1] + 0.5`, x 60.5, in the hall's own coordinates (you have 29 for the latter; in a large hive the hall stands 8 cells along).
3. **`sanguine: "ends"`** (always when the hall lies in the north): the Mill Gallery is not behind the lane but off the hall's south end, the Lower Ward off its north end. `d2.lower` in `frame("lower_ward")` and the hall's loop are free (I moved the ichor main away from both). `d2.bobbins` reaches from the frames through the wall
   and cannot: there lay the belt within the gallery, or through its door (own coordinates of the hall: x 68..71, z z1..z1 + 3); the plasma main hangs over (82, 18) of the gallery's frame and leaves by that door.
4. **`warm: "south" | "north"`** (the Root Hall beside the Warm Gallery): your loop through both halls runs through rock and thorns. Lay two: one in `frame("warm_gallery")` (your small hive's: x -15..-2) and one in `frame("root_hall")` round the dome; or an L through the door (root_hall's own x -18..-16, z 27..32).
   `d2.combs` the same: the small hive's rope.
5. **`coil: "narrow"`**: the hall is 5 cells less across (own x 62..80, wheels about x 71 +- 3.6, strings at 79). Hang the loop from the box, not at x 79..83.
6. **`recovery: "arcade"`**: bone piers with beams across the wing. I broke the beams, two cells wide, over both sides of your loop (z0 + 4 and z1 - 2), so the rack goes through them: the loop is free as you laid it.
7. **`galley: "over"`**: both halls are turned half round, `frame("well_hall")` is right for `d3.well`. I moved the starts of the sap and water mains to the halls' inner ends: the loop is free as you laid it.
8. **What ends at the column stands still**: `d2.post.heart` ends at the Heart's console, which is at (35, 29) in every variant, `d2.post.cantor` and `d3.post.gel` at the landing: lay their hall ends in the hall's frame, their inner ends in the plan's, and let them come in along `h.sectors[...]`.
   The Mending Hall (quiet) stands in an inner quadrant of deck 2 with "ends"; the three inner rooms of deck 3 change quadrants (`frame("gut_annex")` and so on).

If anything of mine stands in your way, write it into `F/runs/z6/from_ways1.md`; I look there.
