# WP-26 re-verify round 2 - checklist (this verifier's own)
- [x] read coordinator notes, verdict, repair report, plan section, decisions
- [ ] read every commit in full, signatures, attribution, owncheck, merge check
- [ ] rerun probes P1..P6 on head
- [ ] attack each fix from another side
- [ ] acceptance suites via hrun wp26-rv2 (+ base for a failing one)
- [ ] browser half of people suite; sheets read
- [ ] content scan of added lines
- [ ] reverdict.md / reverdict.json; remove worktree

## progress (Dec 23, after the context cut)
- owncheck CLEAN vs factory tip; merge-tree clean with factory 3756b6c, fp/wp25, v1img, wp27, wp21a, wp16, wp24, wp22, wp14r3; 13/13 commits signed + attribution.
- hrun wp26-rv2: chores x3 rc=0; ufo_client, people --no-browser, standins, devices, biomech, client_state, words, motion_client, labels, panel_client, hud rc=0.
  factory_client rc=1 under load 15 (timing: frame() 0.05 ms) -> rerun queued `timed`; people browser half queued.
- P1 135/135 watch, nearest 0.456; P2 0 adds; P3 cradle 0.341/-0.424 = base (builder 0.578/-0.676), nothing else moved vs builder but sling/wheel noise; P5 out-of-reach -> lean 0.
- my probes: probes/run.sh <root> <probe.mjs> <out.json>; base tree export: factory/tmp/wp26-rv2/base380
- R1 skirt over every activity/pose/display stand (base vs head): kneeling/squat/crouch hems now rest on the floor (were 10-28 cm through it): good.
  Display stand hip 45 (floating, no floor): hem lifted 9-13 cm, back flare +0.10-0.14 m; <= 1 cm at hip 0, 3 cm at 20. NOTE (small, extreme setting).
- CLIENT 6.12/6.20 confirm ease x1.3 on per, ho 40 bpm. Item material is per mesh, texture isShared: setHeld's dispose is safe (hyp 7 closed).
- OPEN: crate/item shown in a WATCHING unit's lowered hand (hyp 1); tool glow drop at chore end 0.9 -> 0 in a frame (hyp 4); real manager vs _devSounds (6);
  wide boundary probe (8); far-rule flicker for every style; behind-point (3); my mutations; pictures; content scan; doc_delta anchors.
