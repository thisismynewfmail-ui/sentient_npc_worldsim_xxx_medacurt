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

## 09:44 UTC design.md written (whole concept, numbers, verbs, modes, answers). Next: draft kspec + dev (server), then tests, then client.
- Library for own checks exists already: worktree fp-wp31r `tests/kinds/__init__.py` (branch fp/wp31r a5982f9): Ctx, Bed, Her, Panel.
- LESSONS.md #2: no walls, arches or room lamps in my model; must read in coloured dim light.
- WP-31's stub data (runs/wp31s/stub_data.py): draw .005 idle .004 shed 5, eats gel .05 salt .005 water .1 haem 1 (WRONG for haem: see design 7.2), heat .004, tray {"gel": 6}, free label "Open the cuffs", st {dr .25, fr .1, tx 0, warm .25}, distressing False.
