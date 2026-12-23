# WAYS3 verdict: FAIL

Judged at ed2188f1, not at the branch's present tip f801bdb1. The look and the engine are good work; what fails is the contract with the server, and it only shows on a real plan. I did not run the message path against the living server of fp/ways2 (its tables were only read), listen to the sound, or re-run base suites (nothing failed that needed it). My real-plan pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/ways3-v/real; probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways3/verify.

## Findings
1. **bug**: Rails and racks are not where the server has them: ways_math.js rounds corners by another rule than the server. The browser cuts at half the shorter side; ways_path.py shares a side between its two arcs in proportion to what they want.
   - Evidence: verify/vec.mjs: vector path 'greedy' is 0.240 m off in length and 1.78 m in position (5 of 6 paths exact). verify/real.py on the real medium plan (fp/ways1 6e26e0ca): d2.ring 396.41 m in the browser, 379.35 m on the server; d3.ring 353.37 against 330.49; slot positions up to 29.7 m apart. Picture out/ways3-v/real/ring.png: the line is missing along most of the ring, a hatch and racks stick out of the wall. The 8 single-hall loops agree.
   - Fix: Port fillet() from ways_path.py exactly (want[], f(side)=min(1, side/(w+w')), the 1e-9 limits), then hold it to tests/ways_vectors.json and to the real plan.
2. **bug**: The browser hangs other goods on the slots than the server: mix32 and the slot rule differ.
   - Evidence: All 6 mix32 vectors wrong; of 144 slot vectors: gap 45, empties 18, resource 54, count 58 wrong. On the real plan 521 of 616 slots show another gap, empties or resource. Server: mix32 uses (i+1) and (k+1); empties (h>>>8)%7; resource ((h&0xFFF)*sum)>>12. ways3: i and k; floor(h/9)%7; (h&0xffff)%sum. So a rack the player sees full may be a gap for the server's take(), load_of() and stock.
   - Fix: Take ways_path.py's mix32 and slot() into ways_math.js and the Way constructor; rewrite interface.md conventions 1, 3 and 4 (they ask the server to change, but the brief makes ways1's vectors decide).
3. **bug**: The judge does not hold the contract. Without the vectors it only prints a note and passes; with them it fails, and even then it never reads their 'slot', 'speed', 'target' or 'slots' tables, because its layout was a guess ('motion', 'mix').
   - Evidence: With fp/ways1's ways_vectors.json put into tests/: 'FAIL the server's vectors: 6 paths, lengths within 2.4e-1, points within 1782.9735 mm, 6 numbers, 6 wrong'. So the merged tree turns red. The builder reported this as not proven; fp/ways1 reached this repository at 12:21:15, after the last commit.
   - Fix: Read the file's real layout (paths[].at rows of 7, speed, mix32, slot with slot_mix, slots), check every table, and fail when the file is missing once ways1 is merged.
4. **bug**: The binding message from_coordinator.md (12:05) was not followed: ring numbers, rack size and the merge.
   - Evidence: Judge and gallery still lay two rings at r 28.85 / 27.15 and feet + 5.75 (hollow_ways_client.mjs:36,45; hollow_ways_gallery.mjs synth) instead of one loop out on 28.55, back on 27.45, at feet + 5.5 with return wheels. Rack measured (verify/size.mjs): 0.71 m across, 1.31 m along, body from 0.62 to 2.08 m under the rail; ordered 0.80 / 1.0 / 1.65 high, hung 0.4 under. git merge-base fp/ways3 factory-next is still edca05be: ecde7dd was never merged. None of this is in the report's deviations.
   - Fix: Set the ordered rack size, lay the v1.1 ring in judge and gallery, merge factory-next (signed), re-measure the budgets and take the pictures again.
5. **bug**: The ring's return wheels are never drawn. Design section 4 calls the toothed wheel of bone 'a sight of its own'; ways.js makes wheels for upright (hoist) ways only.
   - Evidence: ways.js _rail: 'if (A.up) for ... A.wheels.push'. The server sends 'wheels' on both rings of the real plan (d2.ring: 2 at r 0.55); nothing in ways.js reads w.wheels. verify/forget.mjs: a long loop with a wheel in its plan draws 0 wheel instances.
   - Fix: Read w.wheels in Way / Net._rail and draw them lying flat in a claw of the vault, turning with S; add a judge check and a picture.
6. **bug**: setLoad breaks the light rule: goods hung in sight light up in one frame.
   - Evidence: verify/glow.mjs: empties to 12 lumen cells on a drawn rack raises the drawn glow by 0.952 in one frame (limit 0.05). The judge's light check follows only the way's lamp and power numbers and vLL, not the racks' own glow, though the wrapper says 'nothing that glows moves by more than 0.05 a frame'.
   - Fix: Keep an eased glow per slot (at most 0.05 a frame while seen, at once while unseen) and let the judge measure the light mesh across a setLoad.
7. **minor**: A correction can run a line backwards. The judge says 'never backwards' but tries only 0.4 m.
   - Evidence: verify/glow.mjs: 2.5 m (inside the 1.5 pitch limit) runs 60 frames backwards at up to 2.19 m/s; a halted line corrected by 0.5 m creeps back over all 200 frames measured.
   - Fix: Bound the easing by the line's own speed or take large corrections unseen; test it near the limit and on a halted line, or drop the claim.
8. **minor**: Vessels per rack differ from the server's table, so counts and take() will not match what is seen.
   - Evidence: interface.md / VESSELS: haem 9, ichor 9, gel 9, serum 9, clotsilk 9, plates 6, lumen 12, gems 6, designs 6, salt 9, resin 9, bloom 9, medicine 6. fp/ways2 ways.py: 8, 8, 6, 12, 10, 8, 6, 12, 10, 6, 8, 8, 8.
   - Fix: Agree on one table with ways2 and pin it in a test on both sides.
9. **minor**: The halls team's sight is not asked for, though the brief names it (hub.halls && hub.halls.sight, else decks.js).
   - Evidence: No use of hub.halls in ways.js; only decks.seenIn and its own floor-plan ray.
   - Fix: Ask it fail-soft in _see, or record the reason in the report's deviations.
10. **minor**: A hive whose plan is forgotten keeps its racks on screen. conduits.js clears such nets.
   - Evidence: verify/forget.mjs: after decks.forget('h') 109 racks are still drawn, 1 net kept. Latent: I found no caller of Decks.forget in web/js today.
   - Fix: In _nets drop every net whose id is no longer in D.plans, as conduits.js:1271 does.
11. **minor**: Branch state, not the builder's code: fp/ways3 no longer points at the finished work.
   - Evidence: Reflog: 12:20:30 commit ed2188f1, then 12:21:15 an update with no message to f801bdb1, two seconds after a fetch of the wip branches; fp/ways0 and fp/ways2 have entries of the same second. fp/ways3 and origin's wip/ways3 are both at f801bdb1, so 5 commits (judge, sound, docs) are on no branch. The worktree fp-ways3 now shows their files as staged changes. I judged ed2188f1 and moved nothing.
   - Fix: The coordinator should point fp/ways3 back at ed2188f1 before any repair starts, and find out what overwrote it.

## Tests
- test_hollow_ways_client.py --timing (timed lane, ed2188f1): pass, 45 judge checks, without the server's vectors
- Judge, maths section, with fp/ways1's ways_vectors.json: FAIL: 1.78 m, 0.24 m in length, 6 of 6 mix32 wrong
- verify/real.py: real medium harvest plan, server against browser: FAIL: 521 of 616 slots differ, lengths up to 22.9 m, points up to 29.7 m
- Gallery on ed2188f1 merged (uncommitted) with fp/ways1: runs, exit 0, no console errors; ring picture shows the rails in the wall
- verify/size.mjs, glow.mjs, forget.mjs: rack size off the order; glow step 0.952; backwards corrections; forgotten hive still drawn; return wheels missing
- words, shaders, standins, factory_client, decks, devices (light lane): all pass; decks passed here, so the builder's reported timing failure did not recur

## Checked and fine
- All 8 commits up to ed2188f1 signed; owncheck CLEAN (9 files; run before the branch moved)
- Budgets on the synthetic views: at most 14 draws and 148,244 triangles, 227 racks; rails 4 draws, 5 with the hoist's wheels (disclosed)
- Script time 0.29 ms at the 95th percentile with 225 racks in Node; heap 43 bytes a frame in the middle round (worst round 2947, disclosed)
- Speed and metres match the 5 server vectors exactly; 5 of 6 path vectors exact
- Junk plans and messages, unknown resources, no ways: nothing thrown (judge)
- Stock changes on unseen racks only (judge: 1491 changes, 0 in sight)
- No new shader program (judge)
- Content boundaries: names, docs, code and the builder's pictures read; goods only, no body, face, skull, sac or sexual form; the hoard holds books, a bag and a fiddle; no model names in the new files I searched
- The builder's claim that no server half existed fits this repository: fp/ways1 arrived here at 12:21:15
