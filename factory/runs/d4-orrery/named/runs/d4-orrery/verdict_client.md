# WP-D4.1 orrery, client verdict: FAIL

## 1. (bug) The hive's hands never work this machine from where its units stand: rebalance, unjam and restart are only watched, and collect is out of reach from the stand cell itself.

Evidence: hive2/deck2.py:103 puts the anchor at (64,F2,z), facing EAST, stand (65,F2,z): model frame (0,0,-1), at her feet. KIND.service has unjam/rebalance at [-0.42,1.3,1.34] and restart at [-0.62,0.95,1.0], behind the couch: 2.38 m and 2.09 m away. Run through the real HumanModel and chores.js (edge measured: worked under 1.24 m, given up over 1.35 m), all 7 places tried round the stand give style 'watch' for these jobs. collect [0.94,1.12,0.02] is 1.39 m from the stand: 'watch' there and at 3 of 6 other places (runs/d4-orrery/verify/reach.json). The gallery's chore cell hides it because it stands the Wright beside the point. LESSONS 81 asks for a point near the stand.

Fix: Give each chore a point on the machine within about 1.1 m of (0,0,-1) and clear of her: e.g. carry the counterweight's lever or a tendon pull forward to the front left (about [-0.75,1.1,-0.45]) for unjam, rebalance and restart, and move the collect point to the calyx's front petal (about [0.8,1.1,-0.2]). Prove it in tests with the unit at the row's real stand cell.

## 2. (bug) After 'Withdraw the lines' both lines still run into her elbows. Nothing in the picture shows the clamp or the return in the lines either.

Evidence: kind_orrery.js step 7 draws the lines to elbowL/R whenever an occupant model exists. Tile st has only sp, bowl, tilt, cw, fl. Stand-in run (verify/probe.py): before withdraw and 20 s after it st is unchanged but for sp 0.11 -> 0.10, while the record's lines goes True -> False. The panel answers 'The lines slide clear, and a seal closes over each elbow'; no seal is drawn. The lines are plain flesh tubes without flow, where CLIENT 6.13 asks for blood flowing out while drawing and back on return. This is LESSONS 122.

Fix: Publish the circuit in st (e.g. ln: 0 out, 1 in and still, 2 drawing, 3 returning) with its STEPS, row and reads entries. Ease one number a line: the tip leaves the elbow and hangs in the existing loop. Show direction in the line. Drop the seal from the text or draw it. Add an own check that st changes at withdraw.

## 3. (bug) A finished flask's effect appears on the woman, not at the calyx, and the previous flask jumps up and falls a second time.

Evidence: dev_orrery.flasked sends hollow_flask at anchor + (0.5,1.1,0.5), the middle of the couch over her lap; fx.js draws its glint sparks at that pos. The rack is at model (0.86,0.98,0.02). KIND.onFx also resets s.drop on this effect. The recorded order (verify/order.py) is broadcast hollow_flask with st.fl still 1, then touch with fl 2. So the vial already standing in the rack is lifted 0.5 m and falls again, then the rise of fl restarts the drop for the new one.

Fix: Send the effect from the rack's own point turned by dev f (as body_at does). Remove onFx, since the rise of st.fl already plays the fall; or let onFx only mark that a drop is due and start it when fl rises.

## 4. (bug) A single Orrery is over its own draw budget: 10 draws, budget 9.

Evidence: Unmodified tree, gallery with --sheets device: 'near (L0, occupied): 10 draws <= 9 ... alone: 10 draws, 13712 tris', exit 2 (out/d4-orrery-v/plain). The builder's 8 draws hold only when a second Orrery shares the batch (BATCH_MIN 2), as in --sheets all. The table builds 1 in a small hive, so alone is a normal state.

Fix: Save one draw on the unbatched machine: e.g. fold the footrest into the back's material and mesh, or draw the bands and the footrest as one instanced or skinned bone mesh. Gate on --sheets device as well as all.

## 5. (bug) Long skirts and dresses are cut by the couch (examples at all three heights).

Evidence: check_fit.py orrery, 1.50/1.67/1.92 m, 7 modes, FAIL: bone through the skirt's back about 106 cm2 and chitin 95 cm2 (1.50 m, long skirt), arm bone through the side 25 cm2, lap bands 17 and 13 cm2, footrest 12 cm2, couch back 13 cm2 with a dress. The builder left the occupant box unticked for this. Body itself is clean (nothing over 2 cm); loose long hair goes 5.9 cm into the back pad, inside the tool's 10 cm allowance.

Fix: Set the seat frame's rear rail and rear legs in under the pad (narrower and lower at z 0.28), move the band roots out past the widest skirt or root them on the arm rests, and narrow the footrest's bar. If the cloth over the seat can only be solved in seatGeo or the skirt solver, prove that and route it in needs.md; the bands, footrest and arms are this kind's own.

## 6. (minor) The couch is the weak, cheap part of an otherwise strong machine, and the lap bands hold nothing.

Evidence: out/d4-orrery-v/bands.png, orrery.png, panel_orrery_empty.png: four plain legs, arm rests and footrest rails end in blunt cut stubs, and the footrest is a bare bar with sawn ends: it reads as a camp chair beside the vertebral spine and the rings. Occupied, the two bands stand as separate loose hoops well above her lap and do not meet or touch.

Fix: Grow the legs into one rooted pelvis-free rib cradle flowing from the spine's root (rootFlare and tendonWrap at each foot), end every rail in a tapered claw or dive it into its neighbour, build the footrest from ribs. Lower the bands to lie over the lap with their tips interlocking at the middle, following C.B/occ size.

## 7. (minor) Stopped, jammed and broken are hardly told apart.

Evidence: Builder's state sheet (out/d4-orrery/states/orrery.png), read again: jammed is the stopped picture with the outer ring 8 degrees over; the broken cell is the jammed picture. The docs and the panel promise rings that 'hang crooked'. At 5 m it is not legible.

Fix: Let the counterweight itself visibly slip down the spine and its lever drop, let all three rings sag by clearly different angles (outer 15 to 20 degrees, checked with check_fit), and drain the ring fluid when jammed as CLIENT 6.13 asks.

## 8. (minor) Her persona text names bands that are not drawn.

Evidence: klines/orrery.py PERSONA: 'a broad band across your lap and one over each wrist'. The model draws only the two halves of the lap band (kind_orrery.js orrBand, 2 instances). The builder's review.md also ticks 'bands over the forearms', which no picture shows. LESSONS 72 and 125.

Fix: Drop 'and one over each wrist' from PERSONA, or draw open wrist bands on the arm rests.

## Checked and right

- Diff is exactly the seven files, owncheck CLEAN; every commit signed (19 of 19)
- Budgets in a shared batch: 8 draws, 13712 tris; far 2 draws, 5198 tris; largest glow step 0.08 (bound 0.25)
- Pose: reclined, legs together, arms on the rests, neutral in all rendered modes; hands within 1.3 cm of the rests, soles on the footrest at 1.50, 1.67, 1.92 m; no solid part over 2 cm in her body, struggle and faint included
- Looks: ring tint and spoke glow both change the picture (garnet, white and spoke 0 rendered against the default)
- No power and stopped: rings and spokes stand and dim; pixel changes in the builder's half-second pairs lie only in her own breathing figure
- Silhouette by day and night at 5 m: spine, three crossing rings and the caged bowl are strong and legible; clue lights at the petals readable
- Content: clothed, adult, reclined, lines at the inner elbows only, blood only inside glass and tubes, no enclosure, no gore, no skull or face, no wet look
- Panel pictures legible in the held, failing, empty, sequence and lock states; no wrong figures for an empty couch

## Tests

- device gallery --sheets all: exit 0, all gates pass
- device gallery --sheets device: exit 2: 10 draws against 9
- people gallery holds,standins: exit 0, console clean; stand-in sheet read, the full holds sheet too tall to read, so the four orrery holds were read from the builder's crop
- check_fit (7 modes, 3 heights): RED: skirt cloth, 8 rows; body clean
- test_hollow_factory_client --kind orrery: RED, 1 line: HOLD_KINDS; not re-run on factory-next, the builder's cause (harness does not import poses_all.js) not re-proved
- test_hollow_people --kind orrery: green
- test_hollow_devices, standins, words, shaders --kinds orrery: green
- test_hollow_chores: RED, 2 lines, both about collect at this kind's named point, as the builder reported; not run on the base
- test_hollow_kind --kind orrery: RED, 1 check: U-E haem 0.028 against 0.58; 168 ok, 2 skipped
- test_hollow_panel --kind orrery: green, but by the builder's needs.md it tests a stand-in under this key
- check_mind --kind orrery: green
- verify/probe.py, verify/order.py, chores reach probe: confirm findings 1 to 3

## Notes

Judgement of the look: the spine, rings and bowl are intricate and cold and close to the bar; the couch, footrest and bands are not. No content boundary fault found on the client side. Finding 1's distances rest on the stand cell in deck2.py and the client's own reach test, not on a running hive. Finding 2 was shown from the code and the published state; no picture of the withdrawn state was rendered. The LOAD ON HER gauge reads 1.00 AT THE LIMIT for a healthy woman at the hive's normal rate: that is panel_math's shared formula (rate / hive rate), so it is a question for its owner, not a finding here. Not measured: heap a frame beyond the client suite's own check, sound by ear. My pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery-v/; probes in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery/verify/. The verifier worktree was removed.
