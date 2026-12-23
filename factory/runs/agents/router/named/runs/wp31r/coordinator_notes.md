# Coordinator notes: WP-31 The per-kind runner (REG, I-E, half two)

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
You are WP-31, HALF TWO: the per-kind runner tests/test_hollow_kind.py and tests/kinds/__init__.py. HALF ONE (`wp31s`, another
agent, in parallel) creates the 33 kinds' stubs in every registry; do not touch its files.
- Write runs/wp31r/interface.md early: the exact signature of a kind's `tests/kinds/<key>.py` (`checks(ctx) -> [(ok, what)]`; what
  ctx offers: a stand-in hive, a held woman factory with profiles, fast steps at any scale, a halted twin, the panel through
  WP-21a's test helpers, economy lines settable, chores, a world session for `--world`), so the 33 builders can write against it.
- The runner is the gate every one of the 33 device packages must pass and the tool their builders run dozens of times: generic and
  registry-driven (nothing per kind inside it), quick (`--kind <key>` in seconds, `--only U3,U8`), with failures that say exactly
  which field moved how much against which documented rate, seeds printed and reproducible (FUZZ_SEED).
- Everything plan WP-31 lists: U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5, the kind's own checks, --live, --all, --world. Prove each check
  with a mutation (a broken copy of a v1 kind turns it red). Develop on the 14 v1 kinds: `--all` passes on them where it applies;
  a check that does not apply to a kind is skipped by name with the reason printed.
- WP-21b is moving the 14 v1 kinds to v2 tables in parallel and WP-28 writes the floor fuzz: read the kind through kindspec and the
  Kind hooks, so either form passes.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/wp31r/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
