# PADS - builder's checklist (base f43b66c = factory-next, Dec 23)

- [x] coordinator_notes, decisions, plan 0/4/5/9/App A,C,D, runs/wp27/report.md, biomech.js, bmat.js
- [x] parallel packages: clip edits devices.js (KIND models), test_hollow_devices.py, test_hollow_factory_client.py -> keep my hunks there small
- [ ] devices.js: cradle, berth, loom, memory, echo, LIT_FAM and the batches
- [ ] pinned pad checks in the three tests; the tools' hard-coded pad materials
- [ ] baseline sheets (before): devices gallery + people gallery, every kind with a pad
- [ ] design: pad material (matte, no pink), dressed geometry (membrane over ribs, sinew quilting, tendon straps)
- [ ] seatGeo pads: chair, throne, stool, bench, seatN, couch, deep, bed, board, trough, capsule
- [ ] Hush Cradle's bed
- [ ] budgets, surface heights, light rule, program budget, style v1
- [ ] tests updated + new checks (dressed, low sheen, not pink) with mutation proofs
- [ ] galleries read: near/far, day/night, every kind with a pad
- [ ] merge factory-next if it moved; acceptance; owncheck; report.md, doc_delta.md, builder_report.json

## Findings / decisions
- Pads in play: every seatGeo type (people gallery; no game kind uses seatGeo yet, 33 kinds to come will: client_arch says "flesh pads"),
  the Throatway car's seat (capsule), the Hush Cradle's bed (devices.js cradleBedGeo, material flesh). Berth = resin board, echo = bare bone,
  loom/memory seats = voxel blocks: no pads.
- DESIGN: the tissue travels with the pad's geometry (new float attribute aP: >= 2 a pad's tissue, 0 anything else) and the shared lit
  program reads it, so a pad is hide / sinew / horn whatever material it is drawn with (people gallery and the 33 kinds draw M.flesh; the
  far cradle merges its bed into bone; LIT_FAM and v.pad's lookup by 'flesh' stay as they are). No new program, no new draw.
  merge() (position/normal/uv only) must keep aP too; ShaderMaterial.defaultAttributeValues.aP = [0]; codes start at 2 because a stale
  generic attribute may read 1 (three sets defaults only when a VAO is built).
- FORM: a membrane stretched over transverse ribs (scalloped edge between the rib ends like a bat's wing, ribs' horn ends showing, laced
  to the rails with tendon), no pillows, no headrest pillow (the hide rises over a neck rib), irregular rib spacing, no central ridge/cleft.
- Not mine, to report: `flesh` itself is glossy pink-red by day wherever else it is used (loom sleeve roots, cradle cords, rest wall, maw).
- A3 (audit): "a rigid ribbed bone couch ... no sac closing round her", the hammock is gone: a pad is a TAUT hide on RIGID ribs, flat across
  or falling away at its edges - it never curves up round her (no sling), trough included (its own cross ribs carry the hide).
- COST rule I set myself: no seat costs more than today in total (frame + pads, near and far): throne and seatN sit exactly on WP10_COST's
  caps already. Paid for by re-laying the hidden tray ribs and back slats as the ribs the hide is stretched over (style 'v1' untouched).
  Today's totals (v/t near | far): chair 2382/3592 | 874/1094, throne 9446/12558 | 5290/5816, stool 953/1376 | 370/436, bench 1423/2018 |
  516/604, seatN 5622/7702 | 2938/3302, couch 2414/3648 | 874/1094, deep 2514/3742 | 904/1124, bed & board 1446/2092 | 478/566,
  trough 7219/9916 | 3131/3324, capsule 950/1320 | 310/326; the car's whole frame 1809/2428, its pad 374/640.
- dev harness (scratch): out/pads/dev/{reg.mjs,measure.mjs} (Node, counts), out/pads/dev/layers.png (the bio layers).
