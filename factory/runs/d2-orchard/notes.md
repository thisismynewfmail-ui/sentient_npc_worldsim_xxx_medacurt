# WP-D2.4 orchard - working notes

- [x] 09:11 read coordinator_notes, EARLY_START; branch fp/d2-orchard at f43b66c (no stubs yet)
- [ ] read plan 2.0/0/4/5/9, decisions, integration row 18, designs (selection, CONTROLS 4.2.6, CLIENT 6.18, ECONOMY 8, LAYOUT 5.2)
- [ ] read the code: kindspec, devices, panel, captive_mind, economy, poses, biomech, bmat, kinds_*.js, the v1 kinds nearest
- [ ] design.md
- [ ] drafts of the seven files
- [ ] stubs land -> ff merge -> lay drafts over
- [ ] kspec, procedure, bg, panel, mind+words, tests, model, pose, pictures, page
- [ ] gates, live=True, report, doc_delta, builder_report.json, owncheck

## 09:20 UTC Dec 23: runs/wp31r/interface.md is there (READ IT: the per-kind runner's contract)
- tests/kinds/orchard.py: checks(ctx), optional world(ctx, w), optional REACH = {event|mode|fx|"verb:<v>": fn(bed, her, t)}
- U2: every body/med field the device moves must be in the row's `med` with its `in` (mean over the first gh from `rested`); recovery.rates as well
- U5: every hollow_* fx my module names must be sent once and played by the browser. U7: snap/vals/vitals same keys always
- U8: bg+work in one 1200 s step == 1200 one-second steps within 0.01. U9: no io before session end
- U-E: makes/eats at the row's rates within 2 %, times ECO.rate; nothing in SHED if shed <= 2
- U-W: each will flag 1.0 vs 0.0 changes something; `mind.reads[flag]` of the form `x (1 - 0.35 falter)` is measured; `mind.bg` the same out of the world
- U-C: chores open/refuse/close, unseen fallback. U-M: every mode reached by her own scores, documented m, has words
- G5: never touch outfit
- all seven files done, live; see report.md

## Repair round
- all findings of verdict_server and verdict_client confirmed and repaired but the skirt's back (needs.md 8); see report.md, repair_report.json
