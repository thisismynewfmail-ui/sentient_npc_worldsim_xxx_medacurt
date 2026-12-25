# WP-D1.4 stepmill: report after the repair

Branch fp/d1-stepmill, factory-next 3076f61c merged, live. The fourteen findings that lie in the seven files are repaired; the empty looms and the hem on the steps wait for shared code (needs.md 1 and 5).

## The verdicts' findings
Server
1. salve refused above 0.53 strain: fixed (exposure without the clip; the cap stays in tick and bg). Check at 0.54 / 0.58 / 0.60, in the world and out; red when the clip is put back.
2. a bare head driven after a wedge: fixed (climb() reads the crown, do_crown stops the stall, a record without a crown reads as stopped). Check: jam, crown, unjam out of the world; red without the three guards.
3. restart undoes a fresh stop: fixed, every stall by its own clock. Check with two stalls; red without the clock.
4. looms empty: confirmed, not in these files (`alloc.shift_targets` / `rosters`, no lever in the row); with the kits package since Dec 23. See the ground suite below.
5. words by cause (wedged, broken, at rest, no power, spared), 6. a spoilt save heals, 7. the page says power is on or off, 8. "pairs of shoulders" by the number aboard, 9. `count` 0.2-1.8 % -> about 20 % of the time, 10. safety suite now green: all done.
Client
1. wheels: one tooth count drives all three; they mesh for ever. 4. cover, grease, lamp and the unshipped shaft are modelled (st.box); seen in pictures. 5. the axle's end is one banded hull with claws. 6. bone moved into hide. 7. every segment and gait at her own pace (st.c). 8. the wedge kicks ring and idler back and the stair shivers.
2. shoe through the skirt: gone in all five modes' pictures. The steps' edges still stand in the front of a LONG skirt: shared code, patch ready and measured (needs.md 5).
3. fit: with the body the game now draws (folk/model.js) nothing deeper than 2 cm at any of the six places (1.50, 1.67, 1.92 m; four looks; three modes; my own measure, needs.md 15).
New since the merge: the people's new bodies left a 1.50 m woman's hand 15 cm short of its loop; arm, leg and rail are now worked out from her own measures, all heights and builds within 1.5 cm; own check added.

## Suites
@@SUITES@@
