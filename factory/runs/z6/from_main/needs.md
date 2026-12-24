# WP-Z6 - what the variants found or ask of others (nothing here blocks the package)

Found while turning the halls; not repaired here because the first plan stays byte for byte what it is (its hives would be
the only ones to change) or because the file is another package's.

## In the first plan (variant 0)

Decided: it stays byte for byte, and no hive a player finds is built as it (only seeds 1234, 77, 7, 3).

1. **Seal-doors one can walk round.** Without the key a walker gets past three of the inner seal-doors of the first plan by
   another way (the escape proof holds all the same: every way *up* is closed by the ramp's door, the Masks' Stair's door
   and the towers' upper doors - check i):
   * the Crown's door (deck 2): the dome of the Choir Crown opens into the Long Throat beside it. In every variant the
     Crown stands three or four cells off the ring - or, where there is no room for that, behind a choir screen - so that
     its seal-door is the only way in; the test holds it (o).
   * the West Tower's head on deck 1: the landing is two cells wider than the door's wall (x 16..19 beside x 13..15); on
     deck 2 there is a gap at x 16.
   * the South-East Tower: the Sanguine Hall (z 44 and more) and the Coil Hall of a medium or large hive open into its
     corridor from the side.
2. **A stub.** In a small and a medium hive of the first plan `galley_link` stops one cell short of the cross corridor
   (`galley_well_link`): a dead end of six cells off deck 3's west spoke. The variants join the two.
3. **Bed foot pipes over a vault.** In the first plan 3 / 7 / 8 columns (small / medium / large) of deck 2's floor, the foot
   pipes of the Lower Ward's and Recovery Wing's beds at y -26, lie straight over the open air of a deck-3 vault: no solid
   cell between the two decks there. In the variants a vault under such a cell is one lower (`build.Hive2._footed`).
4. **The Sanguine Hall's relay niche** (large, first plan): the Ganglion's knot niche at (61, 18..19) opens into the ring's
   growth alcove at bearing 337.5. In the variants a bearing whose shell would stand wall to wall with a room is left out.
5. The first plan's **water main** runs straight from the ring to the column, through rock and the West Tower's wall. In the
   variants it goes out by the Well Hall's own way, along the Long Throat and down the spoke.

## For other packages

6. **WP-33 `halls`** (the halls' architecture from the plan message and the voxels): a variant turns whole halls by one to
   three quarter turns about the column (then moves some a few cells) - so a hall's dress must take its frame from the
   hall's box, its voxels or its devices' facings, never from "the Sanguine Hall runs north-south in the east". The
   halls' boxes in the plan message are exact in every variant. The Long Throat's box is the same in every variant; one
   quarter of it may lie up to 2.5 cells inside or outside the circle of r 26..30. To see any variant: build the plan with
   `variant=n` (`hive_gen2.build_hive2`), or take a seed whose hive it is (layout.md 10.6's table). If a hall's turn
   would help the client, the plan message could carry it - `plan["variant"]` is there; the turn is
   `variants.TABLE[n].place(group, size)[0]`.
7. **tools/hive_plans.py, tools/hollow_halls_dump.py** take a seed, not a variant: a seed of the table in layout.md 10.6
   (doc_delta.md) shows each. A `--variant n` handed on to `build_hive2(variant=)` would be one line each.
8. **World suites that let the world roll its hives** now meet variants (test_hollow.py's default world 4242: its first
   two hives are variants 5 and 8). Nothing in them reads a hall's place; if a suite ever needs the first plan it must found its hive
   from a pinned seed (1234, 77, 7, 3).
9. **tests/test_hollow_ground.py --days (package KITS)** builds its hives from seed 3, which is pinned to the first plan so
   that its tuned numbers do not move. Seen on the way (factory-next 1418ad4, the first plan, no variant involved): the two
   medium hives fail "from the second day on no deck's bank ever falls under 0.6" (lowest 0.12 harvest, 0.27 archive; the
   coordinator's own runs 104756 and 105810 say the same). The check "somebody at the looms at 40 % of the looks" sits
   inside the noise: over seeds 3, 5, 6 and both doctrines the first plan gives 10-19 looks of 37 (three of six under the
   15 it asks for), variant 1 11-25, variant 4 9-22 - the layout makes no difference (15.0, 16.3, 15.7 on average), one
   seed is no measure (runs/z6/logs/110652_32189_ground_ab.log).
10. **tools/hive_plans.py `deck_lines`** keeps one glyph per column (x, z) over all three decks, so a device on one deck
   hides the glyph of one straight below it: that one is drawn as plain solid (`#`). Seen where a Mill Gallery stands over
   the Galley or the Well Hall. A key of (x, z, deck) would do.
11. **Whoever builds more into a hall of hive2** (the transport system's rails and lifts, the halls' own structure) writes it
   through that hall's frame - `v = h.frame("sanguine")` (the room's name in `hive2/__init__.py`; every hall of decks 2 and 3
   and deck 1's west wing has one) and the calls of `turn.Turned` (`v.set`, `v.dev`, `v.carve_spans`, `v.cell`, `v.run`...),
   in the coordinates the hall has in the first plan - and it is right in all sixteen layouts, turned and never mirrored.
   Written through `h` with the first plan's coordinates it would stand in the wrong hall in most of them.
   `tests/test_hive_gen2.py --only-variants --variants all` shows it.
