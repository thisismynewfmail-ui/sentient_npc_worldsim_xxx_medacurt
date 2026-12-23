# Coordinator notes: INTEG The integrator of the preview branch (coordinator package)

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
THERE IS NO PLAN SECTION FOR THIS PACKAGE: you are the INTEGRATOR of the preview branch `factory-next` (the trunk + nine
packages merged together for the first time). Each package was green on its own; together some checks fail. Find every cross-package
failure, decide at the root which side is wrong (the code of a package, a test that pinned a stub's behaviour, or a real design seam),
and fix it. Worktree: fp-integ on branch fp/integ from factory-next.
Known already (runs/next/logs/, the quick suites on the preview):
1. `tests/hivetwin.py --self-test`: 'a harmful lever through the hive's answer is caught - a power cut, and the v1 Cantor staffs the wheel':
   the v2 stand-in now has WP-22's Cantor v2, which does not staff the wheel with rested women. The self-test must still prove the
   twin catches harm through the hive's answer: give it a deliberately harmful planted answer (a mutant order), not a v1 habit.
2. `tests/test_hollow_background.py`: B2 (the loom's strain 0.3009 against the exact 0.5 after 12 gh), EQ at the end of the day (out.h1:loom:2
   7 vs 8; staffing of every kind 57.89 % off at the remote tier), sec_b4 IndexError, D6 (no woman still held after three one-day steps),
   B6's times (measure on the timed lane before you call them). Likely causes: WP-21a's session clock and bound, WP-22's real
   decisions and moves (io_moves per tier), WP-16's real wear and faults against the old stubs. B-EQ is a promise to the player
   (watched and unwatched hives live the same life: within 10 % staffing, 15 % stocks): where the unwatched hive really
   lives differently, fix the code, not the number.
3. `tests/test_hollow_economy.py`: 'the suite ran in 3.45 s (< 3 s)' - load; confirm.
Then run every suite of plan 4.3 that exists on the preview (light and Node first, then the heavy ones through hrun, one at a time,
overlapping with your fixing), and compare each red with the package's own branch and with `factory`. For every failure write into
runs/integ/notes.md: the check, the cause, whose code, what you did. Files: any file under sentient/hollow, web/js/hollow and tests that
a cross-package failure needs - with the smallest hunk that fixes the root; list each in allow.txt with the reason. Other agents are
repairing those same packages on their own branches right now (wp21a, wp22, wp16, wp24, wp25, wp26, v1img, wp27, wp14r3): read their
latest commits before you change their file, prefer telling the owner (a note in runs/<id>/from_integ.md, which the coordinator passes
on) when the fault is purely inside one package, and fix what lies between two.
The game itself must run: also start the real server on a scratch world with a v2 hive (tests/smoke_server.py and a small script of
your own that founds a small and a large v2 hive with F6's path, lives two game hours near and far, opens each device's panel, saves,
reloads) and fix what breaks. This branch will be merged into factory as the integration commit set once the packages land.

## Common
Known reds that are NOT yours (compare with the factory tip at your base before reporting a failure): test_hollow_aliens.py seed 777 sections 2 and 5 and seed 4242 section 8 with some hash seeds (WP-23; 777 section 2, the Keeper's order, tipped by the coordinator's every-kind-in-every-hive decision - runs/wp14/report.md section 1), test_hollow_captive_mind.py's 30 s mode check (WP-24); test_hollow_plan_msg.py's sec_place stamp-queue check (intermittent, under re-verification); test_display_stand.py's guard and wall checks under load (seen on the base too; its browser half crashes in this container for lack of memory on every tree); test_hollow_capsule_place.py (main's own test: fails on main itself). Other packages build in parallel on their own branches: edit only your files. Containers here restart (the disk survives): commit each working step at once (signed), keep runs/integ/report.md current as you go. Heavy world suites through hrun heavy (two lanes, machine-wide) and browser runs one at a time under the browser lock (software WebGL here is slow and memory-hungry); never run more than one heavy suite at a time yourself. Emergence matters (the owner: 'ALL BEHAVIORS MUST BE EMERGENT AND ALL FINE-TUNED TO BE PERFECTLY ORGANIC AND EMERGENT AND DYNAMIC AND SYNERGISTIC ... SENTIENT MEANS SENTIENT'): causes visible and chained, nothing scripted, teleported or faked. Content boundaries (decisions.md) override everything.
