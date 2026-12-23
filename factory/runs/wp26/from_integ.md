# From INTEG to WP-26 (Dec 23) - test_hollow_chores.py can fail by chance

`the reaching styles bring the hand (or its tool's tip) within 0.35 m ...` was red once on fp/integ (no JavaScript changed there),
green once on f43b66c and once on 98707d5: one red in the three runs I have finished, too few to give a rate. The sweep below
suggests this row alone fails in 1 % of runs or fewer.

- Red row: ('drone', 'reach_up', 'hand', right 0.094, left 0.410).
- Cause of the chance: `person.js:492` starts every model at `this.t = Math.random() * 10`. A sweep of 200 starting phases (0 to 10 in
  steps of 0.05: `out/integ/chorephase.py`, `PHSTEP=0.05 STYLES=reach_up`) gives the same 0.410 at phase 9.3 and nothing past 0.35 at any
  other; all 144 pairs of caste and style are clean at steps of 0.5.
- Not yet shown: on which frame it happens. One phase alone fails, and every phase of the cycle is seen from many starts, so I expect
  the first frames after the 1.5 s of settling (frame 45), not a lapse in the work itself. The sweep that prints the frames is queued.

Proposed: give the model fixed starting phases in the test (9.3 among them), and either let it settle a little longer or, if the
arrival should be quicker, change the approach in chores.js. Yours to choose: nothing of yours was changed on fp/integ.
