# WP-10b post-merge fix: my notes (agent of the fix step)
Worktree: .claude/worktrees/fp-wp10b-r2, branch fp/wp10b-r2 (off factory 3756b6c). Scratch: out/wp10b-rv/fix/.
Rules: only allow.txt files; signed commits, one per working step; POST_READY.md one line per finding; hrun for suites.

## Checklist
- [x] F3 longBone two condyles + groove (no fold), spar knot end / end:'plain', lamp stalk; outline check + mutation; POST_READY line
- [ ] F2 dry flesh (uGloss .4, SURF.flesh [.02,.55,1,.3]); day + hall sheets
- [ ] F8.2 cartilage matte; F8.1 second sample; F8.3 bellows membrane between horn ribs; F8.4 floor seam; F8.5 ferrule on the flask
- [ ] F4 B-spline height lookup, blended back; SwiftShader cost
- [ ] F5 guards; F6 costs/sentences; F7 junk options
- [ ] final sheets read; acceptance suites; merge-tree against fp/pads + factory-next; owncheck
- [ ] doc_delta.md; report.md 'Post-merge fix'; postfix_report.json; clean worktree; StructuredOutput

## Log
10:25 UTC reading done, start on F3
11:04 UTC F3 committed e75508f (suite 43 green, log runs/wp10b-r2/logs/104222; mutations tools/mut3.sh all red as they should; plain ends = WP-10 exact; spar/longBone never heavier at 0.05..1.6). POST_READY line written.
   edits of w8 = the commit. Pictures pics/heads_w6.png (heads), heads_before.png (before).
11:05 next: F2+F8+F4 prepared together in fix/trees/c1 (tools/apply.py), rendered in one go, committed one by one.
11:12 F8.3 (bellows) and F8.5 (flask) geometry written: tools/apply_geo.py (steps f83, f85), tree trees/c2, stage c2; pictures pics/bellows1.png, flask1.png, flaskTop1.png. Cost at or under the old at q 1 and .45 except claws +60/78 tris (total flask q1 3856 against 3886).
   Browser run r1 (tools/jobs1.json, pics/r1) queued 11:05 (base, trunk, f2a, f2b, f2c, c1).
11:20 r1 read (pics/r1): F3's heads fine in the browser (two knobs, no dome; lamp stalk too). F2: .4/.55 still a white hot spot by day; .28/.7 dry leather -> take that. F8.1 wall good (rows broken; soften the darkest pits). F8.4 floor: better, still dashes (lower the seam's dark, keep the relief). F4: steps gone, chitin sac smooth; envSky's `R.y > 0 ?` draws a hard horizon line on smooth shells by day -> soften by lod. sinew ball still sparkles where a texel ~ a pixel -> B-spline over a wider range with textureGrad. F8.2: matte, but the growth rings read as zebra -> cut their contrast.
11:24 F2 committed e97dcda (biomech 44 checks green, shaders 14 green; mut_f2 red as it should). POST_READY line.
11:39 F6 in the worktree (vertebra body seg by WP-10's budget, ribBand option most: [sides, bands], ribCage passes it; suite: more/tried sweep), suite queued. r2 read: flesh/chitin good, cart stripes -> repainted (paint/cart.js), flask ferrule read as a dome with a tube in its middle (teat!) -> f85 rework: concave ring, dark bore, tube out of the sleeve's SIDE. apply.py restructured (f82 f84 f81 f4 in that order), stage c4 = all four.

## State at 12:06 UTC (Dec 23), after the second context summary
- DONE and committed: finding 3 (e75508f), finding 2 (e97dcda); POST_READY lines written.
- Finding 6: written in the worktree (biomech.js + tests/test_hollow_biomech.py), suite queued in the light lane since 11:39:51 (task bf1taj5jd). THEN: mutation proof (vertebra seg qn(11,q); ribCage without most), commit, POST_READY line, merge-tree.
- Findings 8 + 4: candidate c6 = trees/c6 (rebuild: tools/tree.sh c6 && apply.py trees/c6/web f82 f84 f81 f4 && apply_geo.py trees/c6/web f83 f85 && stage.sh c6). Order of commits: 8(2), 8(1), 8(3), 8(4), 8(5), then 4. Suite additions: tools/tests8.py (library), tools/tests_sh.py (shaders; Python half to write).
- Browser measures of trunk, now, c6 and 11 mutated trees: dump1/<name>.json (task b7wmlm6tg, running).
- Finding 7: tools/apply_f7.py <web root> applied on c6 = trees/c7 / stages/c7 (gate tidy(o) + arguments). Probe optfuzz on c7: 1 bad of 5868 (cableBundle clampEvery tiny), fixed since (Rb as the least spacing): rerun.
- Finding 5: page part in tools/tests_sh.py; source pins and bounds still to write.

### Browser measures (dump1, 12:12 UTC): bounds for the shader suite
sheen steps c6: bone 2/.73, chitin 3/.46, flesh 2/.19 (max/mean of 255), full means 9.43/5.72/2.03. Mutations (step0 max bone/chitin/flesh): veins 21/12/2, pores 9/3/2, trail 28, mirror 10/51/34, age 19, curv 2 (picture does not see it: source pin). BOUND 6 for all.
look.again: now flesh .887/.87, chitin .66/.616; c6 flesh .636/.598, chitin .857/.26; m_once flesh .924/.912. BOUNDS flesh both <= .78, chitin v <= .45.
look.steps: chitin now 9.84, c6 1.21, m_steps 16.4 (bone 1.02, flesh 1.02). BOUND <= 2.5 for the three.
look.shine: flesh trunk 8.47, now 7.19, c6 7.2, fleshgloss 9.45 (weak: the library suite pins the numbers).

## RESUMED 12:54 UTC (Dec 23) by a new agent of the fix step (the one before was stopped from outside)
- Read: resume_note, focus, postverdict (json+md), last_steps, notes. Worktree: 2 uncommitted files = finding 6 as described above (suite + biomech.js).
- Tools of the one before: fix/tools/apply.py (paint/shader steps f82 f81 f84 f4), apply_geo.py (f83 f85), apply_f7.py (f7), tests_all.py (suite additions, one step a commit), states.sh (one tree a commit in fix/st or st2), section.py.
- 12:57 F6: suite 45 ok green on the uncommitted edits (log runs/wp10b-r2/logs/125414); cost sweep q 0.1..1.5 over 34 forms: never heavier than WP-10's. NEXT: mutation proof, commit, POST_READY.
- 12:56 F6 COMMITTED ecca96e; POST_READY line. Order next: F8.2 cart, F8.1 flesh, F8.3 bellows, F8.4 chitin, F8.5 flask, F4, F5, F7.
- 12:57 r4 started (browser): pairs trunk|c9 -> pics/r4, gallery sheets of c9 -> pics/sheets9 (t/r4.out, log runs/wp10b-r2/logs/*bash.log). c9 = st3/s7 (all steps on ecca96e). states: st3/, stages s3_*.
- 13:00 r4 read (pics/r4, pics/sheets9): cart good (matte, ribbed), flesh wall no rows, floor seams run on, bellows hide on ribs (no fibres seen: try a finer uv on the hide), flask ring good. F4's smoothed height leaves a 2-px COMB in chitin's highlights (pics/hose_ab.png): dFdx(hgt) is one value a pixel quad while Ng changes a pixel -> F4 to be redone with the slope taken analytically (B-spline derivative weights x dFdx(uv)), then measured in the software renderer.
- 13:00 F8.2 applied to the worktree (+ comments), suites running (tools/both.sh).
- 13:10 F8.2 COMMITTED 2fe720d0 (amended once: two lines pads edits are left as they were - the comment 'cartilage: pearly' and the rim line). merge_try.sh = file-by-file merge test against a branch. mutlib.py = the whole library suite on mutated copies (mut_f82.txt: all red as they should).
- F4 redone in tools/apply.py (slopeAt: 4 readings half a texel off = a quadratic B-spline's slope, a value a pixel; only the `grad` line is touched, `hgt == tx.a` leaves a pad's own height alone; the 'vec3 N =' line is pads'). apply_cubic.py = the version before (cubic, combs).
- bellows' pins: the re-pins in tests_all f83 were those of folds 9, not of the default: 2337/2726/1524/1095 are right. Cost: near 12628 -> 11916 triangles; up to 2.6 % heavier at some q: trim.
- 13:14 F8.1 COMMITTED aa85b32 (suites 47/15 ok; mut_f81 red; browser likeness 0.887 -> 0.647). dump2 (tools/dump_shaders.py, t/checks_sh.py): trunk, h82, c10 and 8 mutated trees; r6 = pictures trunk|c10. Next: F8.3 (cand/c10 has all the rest).

## RESUMED 23:50 UTC (Dec 23) by the third agent of the fix step (the machine restarted; coordinator's note of Dec 24 00:00 rules)
- New rules: merge factory-next into the branch FIRST; finish the finding I was in (F8.3 bellows), drop what is only style, close. Minor leftovers -> runs/wp10b/later.md, one line each.
- My plan: (1) save the f83 edits (r3/uncommitted_f83.patch), merge factory-next signed, re-apply; (2) F8.3 finish + commit; (3) not only style and already prepared: F7 (junk options hang/run out of memory), F4 (hard steps in chitin highlights), F5 (guards that hold); (4) F8.4 floor seam, F8.5 flask ferrule = only style -> later.md with the ready patches; (5) report, doc_delta, postfix_report.json, clean worktree.
