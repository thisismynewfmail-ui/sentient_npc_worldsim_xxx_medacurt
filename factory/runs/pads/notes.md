# PADS - builder's checklist and running notes (branch fp/pads; base f43b66c, factory-next merged at 1418ad4)

- [x] coordinator_notes, decisions, plan 0/4/5/9/App A,C,D, runs/wp27/report.md, biomech.js, bmat.js, devices.js (cradle, batches)
- [x] parallel packages: clip edits devices.js (KIND models), test_hollow_devices.py, test_hollow_factory_client.py -> my hunks there are small
- [x] pinned pad checks in the three tests (test_hollow_devices.py pins none)
- [x] baseline pictures: out/wp27/g3, out/wp27/p1
- [x] design: the tissue travels with the geometry (aP), the one lit program draws it; hide on ribs, tendons, ligaments
- [x] seatGeo pads: chair, throne, stool, bench, seatN, couch, deep, bed, board, trough, capsule; the car's
- [x] Hush Cradle's bed: hide on ribs of horn that slide on the cradle's posts
- [x] budgets (no seat costs a triangle more), surface heights, no light in a pad, 31 programs still, style v1's frames
- [x] tests updated + new checks (test_hollow_biomech.py 3a, test_hollow_factory_client.py "bed")
- [x] mutation proof (out/pads/dev/mut.py)
- [x] galleries read on the final tree: every kind with a pad, near/far, day/night, women on the pads
- [x] merge factory-next (e6aba67); again if it moves
- [x] acceptance on the final tree; owncheck; report.md, doc_delta.md, builder_report.json

## Decisions
- Pads in play: every seatGeo type (people gallery; no live game kind draws one yet - the 33 to come do: client_arch "flesh pads"), the Throatway
  car's seat (capsule), the Hush Cradle's bed. Berth = resin board, echo = bare bone, loom/memory seats = voxel blocks: no pads.
- aP (float, one a vertex): 0 = no pad; TISSUE.hide 2.5 / tendon 4.5 / horn 6.5 + 0.99 x how taut. Codes start at 2 because a stale generic
  attribute may read 0 or 1 (three sets defaults only when a VAO is built); they stand half a step inside the numbers the shader splits at.
  merge() and mergeX() keep it (0 elsewhere). So a pad is a pad in any lit material and in a far part merged into bone. No new program, no new draw.
- Form: a TAUT hide on RIGID ribs, flat across or falling away at its edges - never a sling (audit A3) -, hollow between its ribs (never full: that
  is a quilt), its edges curving in from rib to rib, bound in tendon; two or so tendons strained along it; ligaments to the side rails; claws at the
  ribs' ends hooked over the rails. A neck rest of bone under the hide where WP-10 had a pillow. No central ridge or cleft.
- Colour: amber mottled into ichor, great veins in a dark halo, small veins that fade out a few steps away (no dashes), pale and thin over a rib.
- No light of its own in any pad: nothing watched, nothing to rate-limit. Lamps behind a hide show through it but for its ribs' shadows (stepLamp
  already limits lamps).
- Cost: paid for by re-laying the hidden tray ribs and back slats as the ribs the hides lie on (style 'v1' keeps WP-10's frames exactly).

## Costs (triangles near / far: before -> now)
chair 3592/1094 -> 3424/988, throne 12558/5816 -> 11936/5416, stool 1376/436 -> 1310/398, bench 2018/604 -> 2010/574, seatN 7702/3302 -> 7414/3148,
couch 3648/1094 -> 3472/988, deep 3742/1124 -> 3534/1008, bed & board 2092/566 -> 2092/492, trough 9916/3324 -> 9646/3318, capsule 1320/326 ->
1308/316, car (frame + pad) 3068/830 -> 3056/820. The cradle: near 8 draws, far 4 (its budget 8/4, 12000 tris).

## Findings on the way
- Fine veins broke into dotted, stitch-like pixels: each part of the relief now fades by its own texel size, and the small veins fade out before
  a pixel spans 2.6 of their texels.
- Dark dots along the ridges of the cradle's bed in the software renderer's pictures: its antialiasing gives a sample at a silhouette the
  depth of the pixel's middle, so the horn's outline under the hide wins a sample here and there (none without antialiasing, none with the hide
  alone: out/pads/dev/dots*.png). Not a hole: the mesh has no open edge. A horn worn pale where the hide lies on it makes them unseen.
- A rib cut through the hide where the pad bends (spined backs, end rolls, the cradle's moulding): the hide stands off by the tangent and the
  mitre; out/pads/dev/poke*.mjs, 15 seeds, both qualities: none left.
- To report, not mine: `flesh` itself is glossy pink-red by day wherever else it is used (the loom's sleeve roots, the cradle's cords, the rest
  niche's wall, the maw's ring); the women's heads hover 5-9 cm over the cradle's bed (CRADLE_BED, WP-27).

## Second agent (after the restart; the old out/pads pictures were lost, all redrawn)
- merged factory-next at 90af7d5a; the unfinished edit (uneven, askew ribs; tangents clear the whole rib) kept and committed
- test 3a: 12 more seeds of every seat, near and far; armrests back to 9/8 rows (seatN 6/5: its vertex budget); mutation proof 6 of 6 caught
- costs now: chair 3592/1012, throne 12104/5440, stool 1310/398, bench 2010/574, seatN 7414/3148, couch 3640/1012, deep 3702/1032, bed & board 2092/492, trough 9646/3318, capsule 1308/316, car 3056/820
