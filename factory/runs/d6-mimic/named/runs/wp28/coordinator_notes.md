# Coordinator notes: WP-28 Med v2, recovery, the floor ladder, the floor fuzz (FRAME, I-E)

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
WP-28 is yours: med v2, recovery, the floor ladder, the floor fuzz. Merged or in your base and yours to build on: WP-20 (records,
looks), WP-21a (the session clock, the RX rule, the guard; read runs/wp21a/report.md and repair notes), WP-22 (alloc/cantor: the
recovery reserve, med.draw_t in the Cantor's budget chain; runs/wp22/report.md), WP-24 (calls/hush in the mind), WP-05/econz (the
care reserve, let_out_cold, the lit-pen rule).
- hot files: devices.py (the `tended` record, the ladder hooks), dev_cradle.py (OUT / IN_CRADLE / drift: the rates), kindspec.py
  (draw_kinds, the daily draw budget, `rested`). WP-21b edits dev_cradle.py's controls table and the other dev_*.py in parallel: keep
  to the rates in dev_cradle.py. `nopreg` edits devices.py's put paths (one line): stay clear of it.
- the floor is the program's promise: no device kills, maims or leaves a lasting mark. Prove it hard: the fuzz's 13 profiles x {40x,
  200x} x 2 game days over the 14 v1 kinds with a rotating printed seed, in and out of the world; the let-out woman left 12 gh on a
  cold dark deck; a hive unloaded for days; every new med field recovers fully. The device packages will run your
  `test_hollow_floor2.py --kind <key>` as their floor gate (plan 2.0 line 4): make `--kind` work for any registered kind, with clear
  one-line failures, and document its flags at the top of the file.
- calls/hush caps (D7) also touch the minds' reads (WP-24): check the numbers agree with ECONOMY 8.3 and captive_mind's use.
- WP-23 (castes) reads your `tended` record: write its shape and lifetime into runs/wp28/interface.md as soon as it is stable.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/wp28/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
