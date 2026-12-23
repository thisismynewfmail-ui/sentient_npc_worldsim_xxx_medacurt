# PADS: the seat pads as living material

Branch fp/pads, head 28491ba1, factory-next merged at 90af7d5a. Files: biomech.js, bmat.js, devices.js (the cradle's bed), test_hollow_biomech.py, test_hollow_factory_client.py.

## What changed
Every pad (chair, throne, stool, bench, seatN, couch, deep, bed, board, trough, capsule, the transit car's seat, the Hush Cradle's bed) was a smooth glossy
red-pink cushion. It is now a veined hide strained over ribs, hollow between them, bound at its edges in tendon, with tendons across it and ligaments to the
rails. The tissue is a vertex attribute (aP); the one lit program draws it matte in amber, ichor and dark bone. No new program or draw call, no light in a pad.
Ribs stand uneven and a little askew, differently for each seed. style 'v1' keeps WP-10's shapes, in the new tissue.

## Acceptance (hrun; logs in runs/pads/logs)
| suite | lane | result |
|---|---|---|
| test_hollow_biomech.py | light | rc 0, 54 ok (final tree) |
| test_hollow_factory_client.py | light | rc 0, 67 ok (final tree) |
| test_hollow_devices.py | light | rc 0, 79 ok (final tree) |
| test_hollow_shaders.py | browser | rc 0, 22 ok (final tree) |
| test_hollow_people.py | browser | rc 0, 210 ok (seatN's armrest rows were changed while it ran) |
| test_hollow_decks / chores / standins | light | rc 0 (before that last armrest change) |
| devices gallery: cradle, throatway, loom, memory | browser | no browser or shader errors; exit 2: throatway "far triangles 868 <= 40 % of near 868" - it is still a stub; factory-next fails the same gate |
| owncheck --base factory-next | | CLEAN (5 files) |

Costs, triangles near/far against WP-10's: chair 3592/1012 (3592/1094), throne 12104/5440 (12558/5816), stool 1310/398 (1376/436), bench 2010/574 (2018/604),
seatN 7414/3148 (7702/3302), couch 3640/1012 (3648/1094), deep 3702/1032 (3742/1124), bed and board 2092/492 (2092/566), trough 9646/3318 (9916/3324),
capsule 1308/316 (1320/326), car 3056/820 (3068/830). Cradle: 8 draws near, 4 far (budget 8/4), 9602 triangles (12000).

Mutations (out/pads/dev/mut.py), each caught by the pads' own checks: hide full like a quilt, hide sunk into its ribs, glossy, pink, hall mirrored in it, aP lost.

## Pictures read (out/pads)
- dev/s1-s3.png: every seat type by day, from above, at night, from low at the side, at 5 m, and its far part at night (before the armrest change)
- dev/close.png against dev/close_base.png: chair and seatN at 1.1 m, day and night
- gd/cradle.png: the cradle's 12 cells; gd3/throatway.png; dev/loomcmp.png (loom against the base: only its moving arms differ)
- gp/hollow_cradle.png and gp/hollow_holds.png; gp2: women on every seat type
All pads read as hide on ribs; none glossy, pink or cushion-like. The night cells are very dark, pads and bone alike.

## Limits of the evidence
- No live kind draws a seatGeo pad yet. The new kinds' poses name no seat, so the people gallery shows them seated on nothing. gp2 was made with a scratch copy of
  the gallery (dev/people.mjs) that assigns a seat to each pose - my pairing, not the kinds'.
- The pictures of the first agent were lost with the machine; everything above was redrawn.
- All pictures come from software WebGL.

## Seen, not mine
- `flesh` elsewhere is still glossy red by day: the loom's sleeve roots, the cradle's cords.
- The people gallery's cradle sheet lays her across the narrow stand-in bed, head and feet over its sides.
- The bench's foot bar stands unattached (it did before): the kind that uses it must carry it.
- The women's heads hover 5-9 cm over the cradle's bed (CRADLE_BED, WP-27; measured by the first agent, not again by me).
