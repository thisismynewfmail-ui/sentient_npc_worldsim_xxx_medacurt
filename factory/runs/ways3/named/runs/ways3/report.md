# WAYS3

The racks run in the browser on branch fp/ways3 (8 signed commits, not pushed): bone rails, trolleys, rib-cage racks, 21 load shapes (empties included), hatches with a parting curtain, the hoist chain, swing, a halt or jam running down the line as a wave, levels of detail and sound. With them come a judge test, a picture tool and the browser half of docs/hollow-kinds/ways.md. Everything was tested on lines the tests and the gallery make themselves: the server's half does not exist yet, so nothing has been compared with real server output.

- 6d1c6eef The Ways in the browser: the path, the motion and the slots (ways_math.js)
- 0b03cbdf The Ways' geometry: rail, trolley, rack and the vessels of every load (vessels.js)
- f801bdb1 The racks run in the browser: rails, trolleys, racks, loads, hatches, the hoist (ways.js) and their gallery
- b9e232b7 The racks judged: budgets, positions, unseen loads, the lurch, light, walls, junk; grown hatches, a softer seam
- fc419670 The racks are heard: a rumble that follows the line's speed, a click a rack, a jam that grinds (fx.js)
- 91c6bc21 The Ways' page, the browser's half; rounder ribs, a greener ichor
- 492005bc The farthest rack's unused shape taken out (vessels.js)
- ed2188f1 The judge measures honestly: wall time alone decides, the heap by the middle of nine settled rounds

## Acceptance
- **Judge test (test_hollow_ways_client.py --timing, timed lane)**: pass, 45 checks, 3 runs of 3 on the final code
- **Budgets: racks 14 draws / 160k triangles**: pass: at most 14 draws, 148,244 triangles over 26 views with up to 227 racks
- **Budget: rails and hatches 4 draws**: partly: 4, but 5 where a hoist's wheels are in view; the judge allows that fifth
- **Script time 1.2 ms p95 with 220 racks**: pass: 0.41 to 0.47 ms wall time with 225 racks in the last 3 runs, in Node. In the browser 0.2 ms p95, max 8.2 ms, with only about 20 racks drawn
- **Heap at most 256 bytes a frame**: pass: 43 bytes, the middle of 9 settled rounds of 1600 frames. The worst round averaged 2947 bytes a frame; a probe points to the engine recompiling after the test's forced collection
- **Positions equal to the server's**: NOT PROVEN: exact against the design's formulas as written in the test; tests/ways_vectors.json and ways_path.py do not exist yet
- **No load changes in sight; light rule; fail soft on junk; no new shader program**: pass in the judge (light at most about 0.026 a frame)
- **Sound**: pass against a fake audio context only; nobody has listened to it
- **Pictures**: all views rendered and read on near-final code: ring, night, hatch, film, halt, jam, rail, loads, hoist, gallery, hall
- **Regressions**: words, factory_client, devices, standins, shaders pass. test_hollow_decks: 1 failure, a build step of about 80 ms; the same check fails on the untouched base (78.9 ms)
- **Ownership, signatures, clean tree**: owncheck CLEAN (9 files), 8 of 8 commits signed, tree clean; a trial merge with factory-next (ecde7dd3) had no conflict

## Deviations
Rails take a fifth draw where a hoist is in view. The judge's timing and heap checks were rewritten near the end because my first versions (smaller of two clocks, best of several rounds) could only flatter; the figures here are from the stricter ones, and the 53 bytes and the 0.17 to 0.25 ms from earlier runs should not be quoted. Rounding, a loop's metre 0, mix32 and the slot rule were left open by the design: my choices are in interface.md and the server must match them.

## Notes
Next: ways1 must follow conventions 1 to 5 in runs/ways3/interface.md, or tell me what differs. The layout in which the judge reads ways_vectors.json is my guess and may need a small change when the file comes. Until the server sends ways in its plan, the game shows no racks; only the gallery's own lines do. Very close up (under about 0.6 m) surfaces show a speckle that comes from the existing lit shaders at large world coordinates; it is visible in the rack-height pictures. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/ways3/g.
