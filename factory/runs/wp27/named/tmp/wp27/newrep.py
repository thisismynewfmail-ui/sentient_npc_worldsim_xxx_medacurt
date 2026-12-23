p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp27/report.md'
s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
rep("# WP-27 Visual tooling v2 (CLIENT, I-D) - builder report\n","""# WP-27 Visual tooling v2 (CLIENT, I-D) - report (the builder's, corrected and continued by the repair)

**Section 0 is the repair's and is what stands; sections 1-6 are the builder's record, corrected where the verdict or the
repair found them wrong (marked).**

## 0. The repair (verdict: 11 findings, all real, all fixed)

Branch `fp/wp27`, factory 3756b6c merged in (76de307e). Three agents worked on it (two were stopped by restarts); the last
one took over at 5518c3d4, finished the uncommitted stage change (2f1234d4) and made every run of 0.2 afresh, since the
earlier outputs under out/wp27 were lost with their machine.

### 0.1 The findings

| # | fix | proof (tests/test_hollow_tools.py; "mutation" = the guard broken by hand, the suite red, restored) |
|---|---|---|
| 1 chore cell | `chorePlace` (new shared module tools/hollow_shots_common.mjs): a unit works only at a point a service row names, standing outside the device; with no row it watches beside it, arms down, facing as the device faces. `window.__hands` measures its hands against everyone held, over a whole turn of the work; under 0.3 m (0.2 m at a row) fails the run, in the gallery and in the tour. The hand rule is in the content gate, the chore cell's box and the tour's chores group | mutation: a job invented without a row -> 2 FAIL. Pictures: the unit stands beside all 14 kinds, its hands 0.87 m or more from any captive |
| 2 false reading | section 3 below corrected: the cocoon is a closed pod on this tree and fails the gate; the berth's occupant goes through its head-end cap. Those boxes are open, with notes, in out/wp27/g4/review.md | read again in g4 |
| 3 gate narrowed | one CONTENT_GATE of 13 lines for the four tools: hatching "round a person or not", egg and dome, the growth bud, the Throatway, the attachments in full, the hand rule | mutations: hatching narrowed -> 1 FAIL; attachments narrowed -> 1 FAIL |
| 4 no GPU path | `--gpu auto/on/off` in the devices gallery and the tour; the renderer is read from the browser's WebGL and recorded in report.json / tour.json; software is labelled an upper bound | stand-in browser; mutation: always software -> 3 FAIL. No GPU here, so a real one is untried |
| 5 no review.md | the people gallery and hollow_ui_shots write one (gates, content gate, a box per picture) | mutations: the gate left out of either -> 1 FAIL each |
| 6 boxes without pictures | only pictures made get a box; the rest is a line "not made: ... - why" | the suite's review checks; g4/review.md |
| 7 failing fixture | the woman is bled to the vital floor's mark on a stand-in hive and eased by the framework's own step: health 70 %, blood 63 %, "blood loss" | mutation: not bled -> 3 FAIL; all v1 and v2 failing panels read |
| 8 main-checkout guard | roots come from the checkout's .git (commondir): the main checkout, the shared git folder, every linked worktree, wherever they stand | mutation: main checkout not derived -> 4 FAIL |
| 9 exit codes | one gate list and one exit rule: 1 browser errors or lost pictures, 2 any other failed gate; a flag or "not judged" is never a pass and never fails | mutation: exit always 0 -> 38 FAIL |
| 10 --found | checked against the server's own SIZES and DOCTRINES; tour.json's gate compares what was founded | mutation: unknown size let through -> 1 FAIL |
| 11 glyph | relabelled as what is drawn: an old save's glyph at full strength, by day and night | hollow_gear.png |

Found by the repair itself and fixed (the commits say how): a flag a tool has not was dropped in silence; effects were sent
with wrong fields; v2 panel states were blank; a founding was given up too early; people lay beside their beds; a head cut
out of a close look went unsaid; the stage's blocks were hand-made boxes (now the game's own mesher, tiles and shader).

### 0.2 Runs (all rc 0; logs in runs/wp27/logs)

@@RUNS@@

### 0.3 What the pictures show that is not WP-27's (routed)

* **Cocoon**: a person inside a closed translucent ovoid - fails audit A3 until V1IMG's back-shell is in (coordinator).
* **Berth**: her head and a hand pass through the head-end cap; its `detail` camera shows her body without her head (clip
  package / WP-18, WP-19). Its panel says "pod"; the cradle's says "A chrysalis" (texts' owner).
* **Vine**: a cluster of clear, lit, egg-like bulbs - to be judged against "no egg-like ovoid" (art owner).
* **Memory Loom, Labor Loom**: with the real blocks drawn, both seats are plain square blocks and the woman's legs go into
  them (clip package / art owner). **Maw**: its `detail` camera looks over her head. **Seat pads**: still glossy pink or red.
* **Panels through the v1-to-v2 adapter** (hollow_ui_shots, frame): raw keys `_how`, `gk`, `plasma_ml`, and "Load on her 1.00,
  at the limit" for a woman just put in (WP-21a).

### 0.4 For the merger

Into `factory` clean. Into `factory-next` (90af7d5a) one conflict, tools/hollow_people_gallery.mjs: take this branch's file
whole; what the preview line changed in it since a13da2c (--kinds, 6772254f; the couch's back, f250c0da) is in it. @@NEXT@@
""")
rep("`cocoon.png`: the V1IMG back-shell (no pod). Every occupant clothed;","**Corrected**: `cocoon.png` is NOT V1IMG's back-shell, which is not on\n  this tree: it is a closed amber pod round a standing woman and fails A3; and in `berth.png` her head and a hand pass through\n  the head-end cap. Every occupant clothed;")
rep("* Content gate: nothing sexual, no pod or sac round anyone, no wet look,","* Content gate (**corrected**: the cocoon is a pod round a person and does not pass): nothing sexual, no wet look,")
rep("## 1. What was built\n","## 1. What was built (the builder's record; section 0 says what the repair changed)\n")
open('/tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp27/report_new.md','w',encoding='utf-8').write(s)
