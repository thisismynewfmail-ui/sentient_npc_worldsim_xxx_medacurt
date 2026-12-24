# WP-26 repair round 2 - my checklist (head at start: 98707d5)

- [x] 0 probes copied to repair2/, findings confirmed on 98707d5 (before numbers kept in out/wp26/repair2/before/)
- [x] 1 the hand's path (chores.js + person.js), guide beyond her middle watched, heads apart
- [x] 2 the light out before the tool goes (four ways out)
- [x] 3 a watching unit shows no lifted / poured / two-handed prop
- [x] 4 section K judges each case by what its target is; a kind with a table registered in the suite
- [x] 5 the far rule on the raw point (behind, far to the side)
- [x] 6 landmarks: the remainder while the manager sounds the kind; doc delta r 90 / 60
- [x] 7 no skirt floor on the display stand
- [x] 8 the suite: seeded, standing start, every frame, dispose, material, seats sampled; doc delta sentences true
- [x] mutations: each new check red
- [x] verifier's probes after
- [x] acceptance suites through hrun (chores, ufo_client light; people browser + no-browser; the related ones)
- [x] pictures read with the content gate
- [x] report.md (Repair 2), doc_delta.md, hand-offs; owncheck; merge-tree with factory / factory-next; clean tree
- [x] repair2_report.json, StructuredOutput once

## Confirmed on 98707d5 (the verifier's probes, my run, out/wp26/repair2/before/; `sum.py <dir>`)
1 r15 351 cross before her trunk, 267 within 0.15, nearest 0.005; r14 stalk 360/360 through the glass (0.28-0.83 m), 45 under 0.15; r5 150/360 peaks > 0.1 past -> real
2 r6 -0.90 / -0.45 / -0.90 / -0.75..-0.825 / -0.75..-0.825 -> real      3 r6 16 of 16 watching units show a lifted/poured/two-handed prop, the crate over the right thigh -> real
5 r10 behind 419/540, side 27/405, 4-6 m beside 28/270 worked -> real      7 r13 -> real (hem lifted)      4, 6, 8: to confirm (suite with the two tables; r9; by reading)
(r8, r14, r15, r16 give worldPos (0,0,0) while the unit stands elsewhere: the anchor they imply is 0.7 m off - her middle is unknown to the code there)

## Design (chores.js + person.js)
- chorePose decides (style, prop, carriage, live hand targets on `out`), choreArms draws the hands AFTER person.js's smoothing on the torso as drawn: each hand's working end
  (tool's tip, else grip) goes up a column close to the body to the point's height, straight out, and back the same way; joints solved each frame, not eased.
- cycle: k held at the end of a cycle (0.9999: a lever up, nothing poured) until the hands are there (`on`), then from 0; n counted from there.
- a tool changes only with the hand home and its light out; crate lowered in both hands; watch shows no lifted/poured/two-handed prop.
- guide: the hand on the point's side; beyond her middle (T.her, else the anchor cell's middle within 0.45 m of the point) watched; the head stays off hers.
- far rule on the raw point; not ahead -> watched. No skirt floor with s.disp. fx: the remainder under the manager's sound.

(round 2 finished on d73072d6: report.md, Repair 2; what was not run is said there.)
