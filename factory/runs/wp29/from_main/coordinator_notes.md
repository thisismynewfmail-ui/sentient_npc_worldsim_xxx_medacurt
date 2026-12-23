# Coordinator notes: WP-29 The balance harness (ECON, I-E)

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
WP-29 is yours: the balance harness. In your base: WP-05/econz (economy.py), WP-15 (logistics), WP-16 (growth), WP-17
(background), WP-22 (Cantor v2). Routed to you: WP-15 -> call `H.logi.beat(hive, now)` after each beat2.run in the harness.
- The harness is the tuning instrument for all six device waves (the live-subset mode, plan 2.0 'The wave's harness rule') and for Z1:
  make its output readable (a one-screen summary per run: the lines and stocks over time as small text sparklines, every H-check with
  its number and bound, the first moment something went wrong and why), JSON + CSV beside it, seeds printed, resumable per cell of the
  matrix, fast (profile it; numpy is available if the project already uses it - check - else plain Python).
- Scenarios by name as ECONOMY 10.4 lists them, with the kinds not yet live skipped by a printed line.
- H-checks that fail today on the 14 v1 kinds because a producer is not live yet run on the line's fallback; a failure that is a
  real imbalance goes into runs/wp29/findings.md with the numbers (the economy closer tunes it): do not hide it by loosening H.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/wp29/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
