# Coordinator notes: WP-31 The registry stubs for the 33 kinds (REG, I-E, half one)

## Your base is the integration preview (read this first)
`factory-next` = the trunk `factory` + the current heads of the packages still in their last checks: WP-21a (fp/wp21a), WP-22
(fp/wp22), WP-16 (fp/wp16), WP-24 (fp/wp24), WP-25 (fp/wp25), WP-26 (fp/wp26), v1img (fp/v1img), WP-27 (fp/wp27), WP-14's births
fix (fp/wp14r3). Wherever a note below says one of them "is merged in factory", read: it is in your base. Their verifiers may still
change details (small repairs on their own branches): build against their interfaces, not against accidents of their code.
- Before your final acceptance runs: `git merge --no-ff factory-next` into your branch if the coordinator moved it since (a merge,
  signed; never a rebase), resolve, re-run what the merge touched.
- Run owncheck with `--base factory-next`.
- A failure that comes from another package's code in the preview: prove it on factory-next itself, write it into your report's notes
  with the evidence, and go on (the package `integ` is reconciling the preview's cross-package failures right now: read
  /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/notes.md if it exists). Do not fix it in their files.

## Your brief
You are WP-31, HALF ONE: the registry stubs for the 33 kinds, the blocks, items, sigils, aggregators, docs index and
tools/hollow_docs.py. HALF TWO (`wp31r`, another agent, in parallel) writes the per-kind runner tests/test_hollow_kind.py and
tests/kinds/__init__.py: do not touch those two files (you create the 33 tests/kinds/<key>.py stubs, each `def checks(ctx): return []`
with a docstring naming its plan section; agree with runs/wp31r/interface.md if it exists).
- THE 33 DEVICE BUILDERS WAIT FOR YOU. Work in this order: (1) the generator script in scratch (runs/wp31s/gen_stubs.py) reading
  design/plan.md Appendix B, integration.md 2.1-2.4 and 3.x, layout.md 8.5, controls.md, client_arch.md Appendix B and the
  amended selection.md; (2) generate, review EVERY generated row by eye against the designs (labels, describe texts under the
  content boundaries, slots, halls, tiers, wants, st keys and steps, poses), one commit; get test_hollow_registry.py,
  test_hollow_words.py, test_hive_gen.py, test_hive_v1_pin.py, test_hive_gen2.py, test_hollow_devices.py and
  test_hollow_factory_client.py green; commit; write `runs/wp31s/STUBS_READY` (the commit sha) the moment that commit is
  good - the coordinator merges it into factory-next and starts the device waves from it - then (3) go on with the rest: the sprites
  and sigils drawn properly (they are what the player sees in the inventory and on the map: as good as the 14 v1 ones or better),
  tools/hollow_docs.py, the docs index, test polish.
- WP-31 was planned after WP-30; the coordinator moved it forward (it is almost all new files). Where a stub needs something of
  WP-30's (the `reserved` list from kindspec.live in hive_gen2, _record2 making records only for live kinds): check what your base
  already does (hive_gen2.py's `reserved`, manager._record2's 'only for kinds the game has') - with 33 more keys in KINDS the
  non-live ones must still stay empty bays: make kindspec.live the test there if it is not yet (hive_gen2.py and manager._record2
  are WP-30's files: keep that hunk to the one condition, list it in allow.txt, and say so in the report; WP-30 builds on it).
- Aggregators (plan Appendix B's table): kinds_fold.js 12, kinds_works.js 10, kinds_engine.js 8, kinds_every.js 3 imports.
- NO stub may be `live`; no hive builds one; the F6 admin list may show them as 'not yet grown' or not at all (say which).
- Texts: every describe line you write is read by players: the hive's cold clinical voice, no banned words, no undressing, no wet
  Lavage, the couch in the Inmost Heart (A3), the opaque car (A4), 'Lift her out of the heart' (A8), dry vapour (B1, B4)...

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/wp31s/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
